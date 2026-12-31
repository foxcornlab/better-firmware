#!/usr/bin/env python3
"""Reproducible C6-only overlay. Never reads or connects to a router."""
from pathlib import Path
import json, shutil, re, subprocess, hashlib

ROOT = Path(__file__).resolve().parents[1]
UP = ROOT / 'upstream/luci-cortex'
OUT = ROOT / 'overlay'
PKG = UP / 'packages'
PINNED_CORTEX='87d3c976cd79a0d068c232b141f03d5b40533a49'
if (UP/'.git').exists():
    assert subprocess.check_output(['git','-C',str(UP),'rev-parse','HEAD'],text=True).strip()==PINNED_CORTEX
originals = {}

def write(rel, text, executable=False):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    if executable: p.chmod(0o755)

def edit(rel, old, new, count=None):
    p = OUT / rel
    s = p.read_text()
    assert old in s, (rel, old[:80])
    p.write_text(s.replace(old, new, count if count is not None else -1))

def method(rel, name, body):
    p = OUT / rel
    s, n = re.subn(r'\n\t'+name+r'\([^\n]*\) \{.*?\n\t\},', '\n\t'+body, p.read_text(), count=1, flags=re.S)
    assert n == 1, (rel, name)
    p.write_text(s)

if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir()
for name in ['luci-app-cortex', 'luci-theme-cortex']:
    for src, dst in [('htdocs', 'www'), ('root', ''), ('ucode', 'usr/share/ucode/luci')]:
        if (PKG/name/src).exists(): shutil.copytree(PKG/name/src, OUT/dst, dirs_exist_ok=True)
for p in OUT.rglob('*'):
    if p.is_file(): originals[str(p.relative_to(OUT))] = p.read_bytes()

R = 'www/luci-static/resources/'
V = R+'view/cortex/'
C = R+'cortex/'
menu_file = OUT/'usr/share/luci/menu.d/luci-app-cortex.json'
menu = json.loads(menu_file.read_text())
remove = ['admin/webphone', 'admin/settings/hardware', 'admin/settings/phone', 'admin/settings/storage', 'admin/services/tailscale', 'admin/network/amneziawg']
menu = {k:v for k,v in menu.items() if not any(k == x or k.startswith(x+'/') for x in remove)}
menu_file.write_text(json.dumps(menu, indent=2)+'\n')
for rel in [V+'webphone.js', V+'set/phone.js', V+'setup.js', V+'set/storage.js', 'usr/share/rpcd/ucode/cortex-setup.uc']:
    (OUT/rel).unlink(missing_ok=True)

# Responsive fixes use each card's available width, including half-width cards.
p=OUT/(C+'dashw.js')
s=p.read_text().replace("E('table', { 'class': 'u-dring-t' }, [",'ringTable([')
s=s.replace("const N =", "const N =",1)
s+="\nfunction ringTable(rows) { return E('div', { 'class':'u-dring-scroll', 'tabindex':'0', 'role':'region', 'aria-label':_('Scrollable chart data') }, [ E('table', { 'class':'u-dring-t' }, rows) ]); }\n"
p.write_text(s)
p=OUT/(C+'dash.css');p.write_text(p.read_text()+'''\n/* C6: wrap at card width, then scroll the table instead of clipping columns. */
.u-dring { flex-wrap: wrap; justify-content: center; }
.u-dring-scroll { flex: 1 1 300px; min-width: 0; max-width: 100%; overflow-x: auto; padding-bottom: 6px; }
.u-dring-t { width: 100%; }
''')
p=OUT/(C+'app.css');p.write_text(p.read_text()+'''\n/* C6: each band scrolls independently; narrow grids never clip their channels. */
.u-cp, .u-cp-band { min-width: 0; max-width: 100%; }
.u-cp { overflow: visible; }
.u-cp-band { overflow-x: auto; padding-bottom: 8px; }
.u-cp-grid { min-width: 420px; }
@media (max-width: 768px) {
 .u-cp { overflow: visible; }
 .u-cp-tog { min-width: 28px; min-height: 28px; }
 .u-cp-grid { min-width: 560px; }
}
''')
# Experimental 802.11s controls, with no mesh interface enabled by default.
write(V+'set/mesh.js',(ROOT/'port/files/mesh.js').read_text())
write('usr/share/rpcd/ucode/c6-mesh.uc',(ROOT/'port/files/mesh.uc').read_text())
write('usr/share/rpcd/acl.d/c6-cortex.json',json.dumps({'c6-cortex':{'description':'C6 setup, mesh and firmware updates','write':{'ubus':{'c6.updates':['stage','cancel','install']},'uci':['cortex']},'read':{'ubus':{'c6.mesh':['status'],'c6.updates':['check'],'cortex.setup':['status']},'uci':['cortex']}}},indent=2)+'\n')
write(V+'setup.js',(ROOT/'port/files/setup.js').read_text())
# IANA public-domain country mappings and browser legacy names. The installed
# LuCI service still supplies the actual POSIX / DST rule used by the router.
tzdata=ROOT/'port/tzdata'
region_zones={}
for line in (tzdata/'zone.tab').read_text().splitlines():
    if not line or line.startswith('#'): continue
    cc,_,name,*_ = line.split('\t')
    region_zones.setdefault(cc,[]).append(name)
tz_aliases={}
for line in (tzdata/'backward').read_text().splitlines():
    fields=line.split('#',1)[0].split()
    if len(fields)==3 and fields[0]=='Link': tz_aliases[fields[2]]=fields[1]
region_names=dict(line.split('\t',1) for line in (tzdata/'iso3166.tab').read_text().splitlines() if line and not line.startswith('#'))
write(C+'setup-location.js', "'use strict';\n'require baseclass';\nreturn baseclass.extend("+json.dumps({'regions':region_zones,'aliases':tz_aliases,'names':region_names},separators=(',',':'))+');\n')

write(C+'set.css',(OUT/(C+'set.css')).read_text()+'''
/* Keep the DNS and Mesh actions below their fields instead of covering them. */
.c6-dns-profile .u-ebar { position: static; gap: 16px; margin: 20px 0 0; padding: 12px 0 0; background: transparent; }
.c6-dns-profile .u-ebar .btn { min-height: 44px; margin: 0; }
.c6-mesh-page .u-ebar {
 position: static; gap: 16px; margin: 24px 0 0; padding: 14px 0 0; background: transparent;
}
.c6-mesh-page .u-ebar .btn { min-height: 44px; margin: 0; }
.c6-mesh-notes { margin-top: 18px; }
.c6-mesh-notes summary { cursor: pointer; }
.c6-mesh-notes p { margin-top: 8px; }
@media (max-width: 768px) {
 .u-set.c6-mesh-page { padding-top: 62px; }
}

/* A short, fully stacked router onboarding on smaller screens. */
.c6-first-run .u-wiz-body [role=status]:empty { display: none; }
/* Keep setup actions distinct from the fields and from each other. */
.c6-first-run .u-wiz-body .button-row {
 display: flex; flex-wrap: wrap; align-items: center; justify-content: flex-start;
 gap: 16px; margin: 28px 0 0;
}
.c6-first-run .u-wiz-body .btn {
 display: inline-flex; align-items: center; justify-content: center;
 min-height: 46px; padding: 10px 20px; margin: 0; white-space: normal; text-align: center;
}
.c6-first-run .u-wiz-body > a.btn { margin-top: 16px; }
.c6-first-run .u-wiz-body .u-fctl > input,
.c6-first-run .u-wiz-body .u-fctl > select,
.c6-first-run .u-wiz-body .u-pw > input { min-height: 44px; }
.c6-first-run .u-wiz-body .u-pw > input { padding-inline-end: 56px; }
.c6-first-run .u-wiz-body .u-pw .u-pw-reveal {
 inset-block-start: 0; inset-inline-end: 2px; width: 44px; height: 44px;
}
@media (max-width: 768px) {
 .c6-first-run .u-wiz-main { min-height: 0; }
 .c6-first-run .u-wiz-main::after { display: none; }
 .c6-first-run .u-wiz-head { margin-top: 12px; }
 .c6-first-run .u-wiz-body .button-row { margin-top: 24px; }
 .c6-first-run .u-wiz-body .button-row .cbi-button-positive { flex: 1 1 auto; }
}
@media (max-width: 360px) {
 .c6-first-run .u-wiz-body .button-row .btn { flex: 1 1 100%; }
}
''')

write('usr/share/rpcd/ucode/cortex-setup.uc',(ROOT/'port/files/setup.uc').read_text())
menu['admin/setup']['depends']['acl']=['luci-app-cortex','c6-cortex']
menu['admin/settings/mesh']={'title':'Mesh','order':35,'action':{'type':'view','path':'cortex/set/mesh'},'depends':{'acl':['luci-app-cortex','c6-cortex']}}
menu_file.write_text(json.dumps(menu,indent=2)+'\n')

# Compatibility interfaces contain no RPC or slot-changing implementation.
write(C+'slot.js', "'use strict';\n'require baseclass';\nreturn baseclass.extend({status:()=>Promise.resolve(null),isTrial:()=>false,banner:()=>[],card:()=>[],keepalive:()=>Promise.resolve()});\n")
write(C+'voice.js', "'use strict';\n'require baseclass';\nreturn baseclass.extend({status:()=>Promise.resolve(null),calls:()=>Promise.resolve(null),bar:()=>[]});\n")
write(C+'update.js', "'use strict';\n'require baseclass';\nreturn baseclass.extend({status:()=>Promise.resolve(null),rawStatus:()=>Promise.resolve(null),popup:()=>Promise.resolve(),useStyles:()=>Promise.resolve()});\n")
write(C+'hw.js', "'use strict';\n'require baseclass';\nreturn baseclass.extend({NOTES:'',gpon:()=>Promise.resolve(null),gponStatus:()=>Promise.resolve(null),fxs:()=>Promise.resolve(null),offload:()=>Promise.resolve(null),gponText:()=>null});\n")
edit(C+'multiwan.js','status: () => Promise.resolve(callStatus()).catch(() => null),','status: () => Promise.resolve(callStatus()).then((s) => Array.isArray(s?.wans) ? s : null).catch(() => null),')
edit(C+'speedtest.js','if (!st) return false;','if (!st?.state) return false;')
edit(C+'speedtest.js','schedule: () => callGetSchedule().catch(() => null),',"schedule: () => callGetSchedule().then((s) => typeof s?.enabled == 'boolean' ? s : null).catch(() => null),")
# Stable LuCI may publish rejected loadPackage promises for absent add-ons.
# Probe with the non-rejecting reader, then load only configurations present.
edit(C+'data.js', 'uci.loadPackage(n).then(() => n, () => null)', 'callUci(n).then((v) => v && Object.keys(v).length ? n : null, () => null)')
edit(C+'set.js', "const c = E('input', { 'type': 'checkbox', 'checked': val ? '' : null", "const c = E('input', { 'type': 'checkbox', 'aria-label': typeof label == 'string' ? label : null, 'checked': val ? '' : null")
# Successful UCI confirmation must not eat rail clicks during the toast.
# A click in this brief window goes through normal full-page navigation,
# canceling the old page's scheduled reload rather than racing a soft swap.
menu_js = R+'menu-cortex.js'
edit(menu_js, "\t\t\tscrolls.set(nav.currentEntry.key", "\t\t\tif (this.applySettled)\n\t\t\t\treturn;\n\n\t\t\tscrolls.set(nav.currentEntry.key", 1)
edit(menu_js, "menu.applying = !!hit && hit[1] != 'info';", "menu.applying = hit?.[1] == 'busy';\n\t\t\tmenu.applySettled = hit?.[1] == 'ok';")

# The plain password form needs no authenticated LuCI startup. Starting LuCI
# before sign-in on stable 25.12 invokes an unauthorized UCI read.
auth = 'usr/share/ucode/luci/template/themes/cortex/sysauth.ut'
edit(auth, '(cx.scripts ?? [])', '(length(auth_assets) ? (cx.scripts ?? []) : [])')
edit(auth, '{% if (cx.scripts): %}', '{% if (cx.scripts && length(auth_assets)): %}')
login_css = 'www/luci-static/cortex/login.css'
write(login_css,(OUT/login_css).read_text()+'''
/* Give the first action a clear edge against the form on touch screens. */
body.cx-blank .u-login-form .u-login-btn { margin-top: 12px; min-height: 52px; }
''')

# Display the release bundled in this image, not a GitHub discovery status.
# The dashboard works offline; the update page retains its own status.
version_tag = json.loads((ROOT/'port/ota/version.json').read_text())['tag']
assert re.fullmatch(r'v[0-9]+\.[0-9]+\.[0-9]+', version_tag), version_tag
dashboard = V+'dashboard.js'
p = OUT/dashboard
s, n = re.subn(r'(?ms)^\t\tconst u = this\.upd;\n.*?(?=^\t\tconst rel = b\.release)', '', p.read_text())
assert n == 1, dashboard
p.write_text(s)
edit(dashboard, "[ `Cortex ${u?.installed?.release || ''}`.trim(),",
     "[ _('Better Firmware'),", 1)
edit(dashboard, "E('a', { 'class': `u-dfw${fwNew ? ' new' : ''}`, 'href': L.url('admin/settings/updates'), 'data-tip': fwTip }, [ fwState ])",
     "E('a', { 'class': 'u-dfw', 'href': L.url('admin/settings/updates') }, [ " + json.dumps(version_tag) + " ])", 1)

# Remove the calls widget from its registry and saved-layout selection.
edit(C+'dashw.js', ", 'calls' ]", " ]")
edit(C+'dashw.js', "calls: _('Phone Calls')", "")
method(V+'dashboard.js', 'loadCalls', 'loadCalls() { return Promise.resolve(); },')

internet = V+'set/internet.js'
write(C+'dns.js',(ROOT/'port/files/dns.js').read_text())
p=OUT/internet
p.write_text(p.read_text().replace("'use strict';", "'use strict';\n'require cortex.dns as dns';", 1))
edit(internet, '\t\t\t/* failover / load balance (package cortex-multiwan) */', '\t\t\tdns.editor(),\n\t\t\t/* failover / load balance (package cortex-multiwan) */', 1)
edit(internet, '\n\t\t\tthis.fibre(),', '')
edit(internet, '\n\t\t\tthis.ponIdentity(),', '')
edit(internet,"set.loadOpt([ set.GPON_ID_CONF, 'sqm', 'g2425g-fibre' ]).then((h) => h.indexOf(set.GPON_ID_CONF) >= 0 || null)","set.loadOpt([ 'sqm' ]).then(() => null)")
for name in ['fibre', 'ponIdentity']:
    method(internet, name, name+'() { return null; },')
edit(internet, "'A cable to a modem or ONT, or the fibre port'", "'A cable to a modem or ONT'")
edit(internet, "ports, br: br.length > 0, pon: true,", "ports, br: false, pon: false,")
method(internet, 'offload', '''offload() {
		const d = uci.sections('firewall', 'defaults')[0];
		const f = new set.Form();
		f.check('software', _('Software Flow Offloading'), d?.flow_offloading == '1', _('Accelerate established connections'));
		f.check('hardware', _('Hardware Flow Offloading'), d?.flow_offloading_hw == '1', _('Use the MT7621 packet engine'), { show: (v) => v.software });
		return [ set.info(_('Offloading can affect traffic accounting and smart queue management. Leave it off when using SQM.')),
			set.editor({ flat: true, form: f, save: (v) => {
				const sid = d?.['.name'] || uci.add('firewall', 'defaults');
				set.put('firewall', sid, 'flow_offloading', v.software ? '1' : '0');
				set.put('firewall', sid, 'flow_offloading_hw', v.software && v.hardware ? '1' : '0');
			} }) ];
	},''')
edit(internet, "[ [ _('Acceleration notes on GitHub'), `${hw.NOTES}hw-accel.md` ] ]", 'null')

mgmt = V+'set/management.js'
edit(mgmt, "\n\t\t\tthis.section('cwmp', _('TR-069'), this.cwmp()),", '')
method(mgmt, 'cwmp', 'cwmp() { return []; },')


# Better Firmware signed release updater, separate from upstream device-specific updaters.
write(V+'set/updates.js',(ROOT/'port/files/updates.js').read_text())
write('usr/share/rpcd/ucode/c6-updates.uc',(ROOT/'port/files/updates.uc').read_text())
write('usr/libexec/better-firmware-ota',(ROOT/'port/ota/better-firmware-ota').read_text(),True)
for item in ('version.json','release.pub'):
    write('usr/share/better-firmware/'+item,(ROOT/'port/ota'/item).read_text())
write('etc/init.d/better-firmware-ota',(ROOT/'port/ota/better-firmware-ota.init').read_text(),True)
write('lib/upgrade/keep.d/better-firmware-ota','/etc/better-firmware-ota.enabled\n')

write('usr/share/rpcd/ucode/cortex-hw.uc', """'use strict';
// No factory partition, GPON identity, voice driver or bootloader access.
return {'cortex.hw':{offload:{call:function(){return {software:true,hardware_driver:null,hardware:null,flows:{total:0,software:0,hardware:0}};}}}};
""")

# Limit authorization to the C6 features. Standard LuCI applies remain unchanged.
for p in (OUT/'usr/share/rpcd/acl.d').glob('luci-app-cortex*.json'):
    obj = json.loads(p.read_text())
    obj.pop('luci-app-cortex-setup', None)
    for acl in obj.values():
        for mode in ['read','write']:
            part = acl.get(mode,{})
            for k in list(part.get('ubus',{})):
                if k.startswith(('g2425g.', 'cortex.voice', 'cortex.gpon', 'cortex.setup', 'cortex.update')):
                    del part['ubus'][k]
            if 'cortex.hw' in part.get('ubus',{}): part['ubus']['cortex.hw'] = ['offload']
            for k in list(part.get('file',{})):
                if 'g2425g' in k: del part['file'][k]
            if 'uci' in part: part['uci'] = [x for x in part['uci'] if not x.startswith('g2425g')]
    p.write_text(json.dumps(obj,indent=2)+'\n')

# Preserve network/radio defaults; set DNS only on an untouched installation.
for p in (OUT/'etc/uci-defaults').glob('*luci-cortex*'):
    if p.name not in ['30_luci-theme-cortex', '80_luci-cortex-uhttpd', '81_luci-cortex-statistics']: p.unlink()
edit('etc/uci-defaults/81_luci-cortex-statistics','pppoe-|pon[0-9]|wg|usbwan|','pppoe-|wg|')
write('etc/uci-defaults/90-c6-cortex', r"""#!/bin/sh
[ -f /etc/config/cortex ] || touch /etc/config/cortex
if [ "$(uci -q get cortex.setup)" != setup ]; then
 uci -q set cortex.setup=setup
fi
case "$(uci -q get cortex.setup.done)" in
 0|1) ;;
 *)
  # Only first boot on an unconfigured router should open the guide.
  pw=$(sed -n 's/^root:\([^:]*\):.*/\1/p' /etc/shadow)
  case "$pw" in '!'*|'*'*) pw= ;; esac
  host=$(uci -q get 'system.@system[0].hostname')
  lan=$(uci -q get network.lan.ipaddr)
  wan=$(uci -q get network.wan.proto)
  done=1
  case "$host:$lan:$wan" in
   OpenWrt:192.168.1.1:dhcp|OpenWrt:192.168.1.1/24:dhcp)
    [ -n "$pw" ] || done=0 ;;
  esac
  uci -q set "cortex.setup.done=$done"
  # On untouched installs keep OpenWrt's assigned pool and add Cloudflare.
  # Do not rewrite an existing custom list or enable deliberately disabled NTP.
  ntp_servers=$(uci -q get system.ntp.server)
  if [ "$done" = 0 ] && [ "$(uci -q get system.ntp.enabled)" != 0 ] &&
     [ "$ntp_servers" = "0.openwrt.pool.ntp.org 1.openwrt.pool.ntp.org 2.openwrt.pool.ntp.org 3.openwrt.pool.ntp.org" ]; then
   uci -q add_list system.ntp.server='time.cloudflare.com'
   uci -q commit system
  fi
  # Keep existing dnsmasq forwarders and WAN DNS choices on upgrades.
  if [ "$done" = 0 ] && [ "$(uci -q get 'dhcp.@dnsmasq[0]')" = dnsmasq ] &&
     ! uci -q get 'dhcp.@dnsmasq[1]' >/dev/null &&
     ! uci -q get 'dhcp.@dnsmasq[0].server' >/dev/null &&
     [ "$(uci -q get 'dhcp.@dnsmasq[0].noresolv')" != 1 ] &&
     [ "$(uci -q get 'dhcp.@dnsmasq[0].allservers')" != 1 ] &&
     ! uci -q get network.wan.dns >/dev/null &&
     [ "$(uci -q get network.wan.peerdns)" != 0 ]; then
   uci -q batch <<'DNS_EOF'
add_list dhcp.@dnsmasq[0].server='1.1.1.1'
add_list dhcp.@dnsmasq[0].server='8.8.8.8'
set dhcp.@dnsmasq[0].noresolv='1'
set dhcp.@dnsmasq[0].strictorder='1'
commit dhcp
DNS_EOF
  fi
  ;;
esac
[ "$(uci -q get 'system.@system[0].hostname')" != OpenWrt ] ||
 uci -q set 'system.@system[0].hostname=Archer-C6'
uci -q batch <<'EOF'
set cortex.clientid=clientid
set cortex.clientid.device_icons='0'
set cortex.ui=ui
set cortex.ui.device_icons='0'
set luci.main.mediaurlbase='/luci-static/cortex'
commit cortex
commit luci
commit system
EOF
# Ad blocking is included, but enabling lists is an explicit user choice.
if uci -q get adblock-fast.config >/dev/null; then
 uci -q set adblock-fast.config.enabled='0'
 uci -q commit adblock-fast
fi
/etc/init.d/cortex-live enable
/etc/init.d/cortex-clientid enable
/etc/init.d/cortex-latency enable
/etc/init.d/better-firmware-ota enable
exit 0
""", True)

# Original Cortex wordmark slot, changed to identify the actual TP-Link hardware.
write('www/luci-static/cortex/brand-logo.svg', '<svg xmlns="http://www.w3.org/2000/svg" width="132" height="32" viewBox="0 0 132 32"><text x="0" y="25" font-family="Arial,sans-serif" font-size="30" font-weight="600" letter-spacing="-1.5">tp-link</text></svg>\n')
write('www/luci-static/cortex/logo.svg', '<svg xmlns="http://www.w3.org/2000/svg"><symbol id="glyph" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#00a8a9"/><path d="M9 9v11q0 4 4 4h2v-4h-2V9m3 4h4q5 0 5 5t-5 5h-1v-4h1q1 0 1-1t-1-1h-1v10h-4V13" fill="white"/></symbol></svg>\n')
for name in ['header.ut']:
    edit('usr/share/ucode/luci/template/themes/cortex/'+name, ": 'Nokia'", ": 'TP-Link'")
(OUT/'www/luci-static/cortex/router.webp').unlink(missing_ok=True)

# Dependencies with no compiled code, installed exactly as their Makefiles specify.
client = PKG/'cortex-clientid'
tables = ROOT/'artifacts/oui-tables'
tables.mkdir(parents=True, exist_ok=True)
subprocess.run(['python3', str(client/'tools/update-oui.py'), '--tables', str(client/'data/oui.tsv'), '-o', str(tables)], check=True)
for src,dst in [('cortex-clientid.uc','usr/sbin/cortex-clientid'),('cortex-clientid.init','etc/init.d/cortex-clientid'),('rpcd-cortex-clientid.uc','usr/share/rpcd/ucode/cortex-clientid.uc'),('acl-cortex-clientid.json','usr/share/rpcd/acl.d/cortex-clientid.json'),('cortex-clientid.keep','lib/upgrade/keep.d/cortex-clientid')]:
    write(dst,(client/'files'/src).read_text(),dst.startswith(('usr/sbin','etc/init.d')))
for p in (client/'files/lib/cortex/clientid').glob('*.uc'):
    write('usr/share/ucode/cortex/clientid/'+p.name,p.read_text())
for p in tables.glob('oui*.tsv'):
    write('usr/share/cortex-clientid/'+p.name,p.read_text())
# Stable 25.12 ucode does not accept object-destructuring declarations.
for rel in ['usr/share/rpcd/ucode/cortex-isp.uc']:
    p=OUT/rel
    s,n=re.subn(r'const \{ c, pending \} = (lookup\(.*?\));', r'const found = \1;\n\t\t\tconst c = found.c, pending = found.pending;',p.read_text(),flags=re.S)
    assert n==2
    p.write_text(s)
edit('usr/share/rpcd/ucode/cortex-clientid.uc','const { mac: addr, dev_id, glyph } = req.args ?? {};','const args = req.args ?? {};\n\t\t\tconst addr = args.mac, dev_id = args.dev_id, glyph = args.glyph;')
lat = PKG/'cortex-latency/files'
for src,dst in [('cortex-latency.uc','usr/sbin/cortex-latency'),('cortex-latency.init','etc/init.d/cortex-latency'),('cortex-latency.config','etc/config/cortex-latency'),('lib/cortex/latency.uc','usr/share/ucode/cortex/latency.uc'),('rpcd-cortex-latency.uc','usr/share/rpcd/ucode/cortex-latency.uc'),('acl-cortex-latency.json','usr/share/rpcd/acl.d/cortex-latency.json'),('cortex-latency.keep','lib/upgrade/keep.d/cortex-latency')]:
    write(dst,(lat/src).read_text(),dst.startswith(('usr/sbin','etc/init.d')))
write('usr/share/ucode/cortex/common.uc',(PKG/'cortex-common/files/lib/cortex/common.uc').read_text())
write('etc/c6-cortex-release',json.dumps({'version':'0.2.0-dev','openwrt':'25.12.7','board':'tplink,archer-c6-v3','cortex_commit':PINNED_CORTEX,'hardware_tested':False},indent=2)+'\n')
method(V+'set/cybersecure.js','draw', '''draw() {
		const installed = !!uci.get('adblock-fast', 'config');
		dom.content(this.root, [
			set.box(_('Ad Blocking'), 'ban', [ E('p', { 'class':'u-muted' }, [ _('DNS filtering for the devices on your network.') ]), ...this.content() ],
				installed ? [[ _('Manage blocklists'), L.url('admin/services/adblock-fast') ]] : null),
			set.box(_('Traffic Logging'), 'scroll-text', [ E('p', { 'class':'u-muted' }, [ _('Traffic per device and the router event log.') ]) ],
				[[ _('Insights'), L.url('admin/insights') ],[ _('Logs'), L.url('admin/status/logs/events') ]])
		]);
	},''')
method(V+'set/cybersecure.js','content', '''content() {
		const f = new set.Form();
		const lists = uci.sections('adblock-fast','file_url');
		f.check('enabled',_('Ad Blocking'),uci.get('adblock-fast','config','enabled')=='1',_('Block listed domains through the router DNS server'),{toggle:true});
		f.text(_('Status'),this.st.running ? _('Active') : _('Stopped'));
		f.text('',set.info(_('Start with one small blocklist. Large lists consume memory. Encrypted DNS clients can bypass DNS filtering.')));
		for (const s of lists) f.check(s['.name'],s.name || s.url,s.enabled=='1',_('Enable blocklist'));
		return [set.editor({flat:true,form:f,save:v=>{
			set.put('adblock-fast','config','enabled',v.enabled?'1':'0');
			for(const s of lists)set.put('adblock-fast',s['.name'],'enabled',v[s['.name']]?'1':'0');
		}})];
	},''')

# Better Firmware is the project name; original module paths and credits remain.
for rel in [V+'dashboard.js', V+'set/overview.js']:
    p=OUT/rel
    if p.exists():p.write_text(p.read_text().replace("_('Cortex')","_('Better Firmware')"))
# Mark changed upstream source files while retaining their original notices.
changed=[]
for rel, before in originals.items():
    p=OUT/rel
    if not p.is_file() or p.read_bytes()==before: continue
    changed.append(rel)
    note='Modified 2026-12-31 for the unofficial Archer C6 Cortex development port; see /usr/share/c6-cortex/NOTICE.'
    s=p.read_text()
    if p.suffix in ['.js','.uc']:
        s='/* '+note+' */\n'+s
    elif p.suffix=='.ut':
        s='{# '+note+' #}\n'+s
    elif s.startswith('#!'):
        first,rest=s.split('\n',1);s=first+'\n# '+note+'\n'+rest
    else: continue
    p.write_text(s)
write('usr/share/c6-cortex/NOTICE', 'Unofficial Archer C6 Cortex development port, 2026-12-31.\nAdapted from dtechterminal/luci-cortex commit 87d3c976cd79a0d068c232b141f03d5b40533a49.\nOriginal copyright notices and component licenses apply. No warranty.\nTP-Link branding identifies intended hardware; this is not a TP-Link release or endorsement.\nSee the supplied source archive, LICENSES and modification script for source and attribution.\nChanged upstream paths:\n'+ '\n'.join(changed)+'\n')
for name in ['luci-app-cortex','luci-theme-cortex']:
    license_file=PKG/name/'LICENSE'
    write('usr/share/c6-cortex/LICENSE-'+name, (license_file if license_file.exists() else UP/'LICENSE').read_text())
# Installer-less overlay: no private key, ISP credential, device MAC or root password.
for p in OUT.rglob('*'):
    if p.is_file() and any(str(p.relative_to(OUT)).startswith(x) for x in ['etc/init.d/', 'etc/hotplug.d/', 'etc/uci-defaults/', 'usr/sbin/', 'usr/libexec/']): p.chmod(0o755)
manifest = {str(p.relative_to(OUT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.rglob('*')) if p.is_file()}
(ROOT/'reports/overlay-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
(ROOT/'reports/source-pin.json').write_text(json.dumps({'cortex':PINNED_CORTEX,'openwrt':'25.12.7','target':'ramips/mt7621','profile':'tplink_archer-c6-v3','delivery':'Official ImageBuilder plus audited file overlay; not an upstream release'},indent=2)+'\n')
print(f'Prepared {len(manifest)} overlay files; no router contacted.')
