/* Modified 2026-12-31 for the unofficial Archer C6 Cortex development port; see /usr/share/c6-cortex/NOTICE. */
'use strict';
'require cortex.dns as dns';
'require view';
'require dom';
'require uci';
'require cortex.data as data';
'require cortex.set as set';
'require cortex.vlanui as vui';
'require cortex.wan as wan';
'require cortex.wanform as wanform';
'require cortex.hw as hw';
'require cortex.speedtest as speedtest';
'require cortex.latency as latency';
'require cortex.chart as chart';
'require cortex.multiwan as multiwan';
'require cortex.wifiwan as wifiwan';
'require cortex.wifiwanui as wwui';
'require cortex.repeater as repeater';
'require cortex.repeaterui as rpui';
'require cortex.bridge as bridge';
'require cortex.bridgeui as brui';
'require cortex.passthroughui as ptui';
'require cortex.chanai as chanai';
'require cortex.ui as cui';
'require cortex.net as net';
'require ui';
'require rpc';

/*
 * Settings > Internet: WAN connections (DHCP, static, PPPoE) on a port of
 * this router, optionally VLAN-tagged, in the "wan" firewall zone, and the
 * fibre (GPON) port: its status, the ONT identity from flash and the
 * bring-up progress (read-only), an owner-typed ONU identity override
 * (/etc/config/g2425g-gpon, staged; never prefilled from the unit's own
 * identity), the fibre port as a WAN port choice, flow offloading (fw4 flow_offloading and
 * flow_offloading_hw) and the speed test schedule and history
 * (cortex/speedtest.js), and the WAN Mode (failover / load balance,
 * cortex/multiwan.js, saved at once), and WiFi as the Internet connection
 * (cortex/wifiwan.js, wifiwanui.js) with the notice for a WAN whose
 * addresses clash with a local network, and the WiFi repeater
 * (cortex/repeater.js, repeaterui.js), which is no WAN, and Bridge mode
 * (cortex/bridge.js, bridgeui.js): the fibre WAN joined to a LAN port for
 * a router behind it, shown as a row of its own in the WAN table and kept
 * out of the WAN lists (WAN Mode, ISP lookup, peak use), and Passthrough
 * (cortex/passthroughui.js): this router dials and the router behind has
 * the public address, shown the same way and switched by the router itself. Edits are staged as UCI changes.
 * Licensed to the public under the Apache License 2.0.
 */

/* the protocols the editor manages and their short names: cortex/set.js */
const TYPE = set.PROTO_LABEL;
const EDITABLE = set.EDITABLE_PROTO;
const callIspWans = rpc.declare({ object: 'cortex.isp', method: 'wans', params: [ 'interfaces' ], expect: { wans: {} } });

/* lets Internet IPv6 through an OpenWrt router in front, to this one only */
const callUpstream6 = rpc.declare({ object: 'cortex.wan', method: 'upstream6', params: [ 'action', 'host', 'user', 'password' ] });

return view.extend({
	/* cortex/net.js: the forms start from the router's own answers */
	redraw: true,
	late: [ 'luci-rpc.getWirelessDevices', 'cortex.clientid.list' ],
	now: [ 'cortex.latency.status', 'cortex.multiwan.status' ],

	load() {
		/* one request for all; no wireless config on a router without radios */
		return Promise.all([ set.useStyles(), Promise.all([ uci.load([ 'network', 'firewall', 'system', 'dhcp' ]),
			set.loadOpt([ 'cortex-multiwan', 'wireless' ]), wanform.load() ]), set.ifaces(), set.ports(), data.load(), hw.gpon(), hw.gponStatus(),
			speedtest.schedule(), speedtest.history(20), hw.offload(), latency.status(), set.loadOpt([ 'sqm' ]).then(() => null),
			data.isp(null), multiwan.status(), ptui.status() ]);
	},

	render([ , , ifaces, ports, snap, gpon, gst, sched, hist, off, lat, gid, isp, mwan, pts ]) {
		this.pts = pts;
		this.isp = isp;
		this.mwan = mwan;
		const fibre = location.hash == '#fibre';
		const speed = location.hash == '#speedtest';
		const accel = location.hash == '#offload';
		const latHash = location.hash == '#latency';

		this.off = off;
		this.lat = lat;
		this.sched = sched;
		this.hist = hist || [];
		this.gpon = gpon;
		this.gst = gst;
		this.gidConf = !!gid;
		this.live = {};
		ifaces.forEach((i) => this.live[i.interface] = i);
		this.ports = ports.map((p) => p.device).filter(Boolean);
		this.snap = snap;
		net.again(() => data.load().then((s) => { this.snap = s; }));
		this.root = E('div', { 'class': 'u-set' });
		if (location.hash == '#new') this.edit(null);
		else if (location.hash == '#wifi') { this.list(); repeater.find() ? this.editWifi(repeater.find(), true) : this.editWifi(wifiwan.uplink()); }
		else this.list();

		if (fibre || speed || accel || latHash)
			requestAnimationFrame(() => document.getElementById(fibre ? 'u-fibre' : speed ? 'u-speedtest' : latHash ? 'u-latency' : 'u-offload')?.scrollIntoView());

		return this.root;
	},

	/* WAN staging lives in cortex/wan.js (shared with the setup wizard) */
	wanZone: () => wan.wanZone(),
	wans: () => wan.wans(),
	bridge: () => wan.bridge(),

	/*
	 * UniFi's Peak Util.: the highest 5-minute throughput of the last day
	 * (collectd's MAX archive of the WAN's device) against the line's
	 * capacity, download / upload. Capacity: the Smart Queues rates when a
	 * queue is on for this WAN, else the newest speed test that went out
	 * through it (older results without an interface count for the
	 * uplink); without either the cell shows the peak rate itself and says
	 * why. Filled in once the RRD is read.
	 */
	peakUtil(s) {
		const i = this.live[s['.name']];
		const host = this.snap?.board?.hostname;
		const dev = i?.l3_device || i?.device;

		if (!i?.up || !dev || !host)
			return null;

		const q = uci.sections('sqm', 'queue').filter((x) => x.enabled == '1' && [ dev, i.device, s['.name'] ].indexOf(x.interface) >= 0)[0];
		const mine = (r) => r.iface ? [ dev, i.device ].indexOf(r.iface) >= 0 : this.isUplink(s['.name']);
		const t = (this.hist || []).filter((r) => r.down > 0 && r.up > 0 && mine(r)).sort((a, b) => b.time - a.time)[0];
		/* Mbit/s */
		const cap = q && +q.download && +q.upload ? { down: +q.download / 1000, up: +q.upload / 1000, src: _('Smart Queues rates') }
			: t ? { down: +t.down, up: +t.up, src: _('speed test of %s').format(new Date(t.time * 1000).toLocaleString()) } : null;
		const cell = E('span', {}, [ '-' ]);

		chart.rrd(data.rrdPath(host, dev), '1d', 'MAX').then((r) => {
			/* if_octets: rx, tx bytes/s; the WAN's rx is the download */
			const peak = (k) => Math.max(0, ...((r?.cols?.[k] || []).filter((v) => v != null))) * 8 / 1e6;
			const d = peak(0), u = peak(1);

			if (!r || (!d && !u))
				return cell.dataset.tip = _('No peak-rate history yet; it starts after a few minutes.');
			if (!cap) {
				cell.dataset.tip = _('Peak in the last day: ↓ %s, ↑ %s Mbit/s. Run a speed test through this WAN (or set Smart Queues rates) to see it against the line capacity.').format(d.toFixed(1), u.toFixed(1));
				return dom.content(cell, `${data.fmtMbit(d)} / ${data.fmtMbit(u)}`);
			}

			const pct = (v, c) => `${Math.round(v / c * 100)}%`;
			const hi = Math.max(d / cap.down, u / cap.up) >= 1;

			cell.className = hi ? 'u-dwarn' : '';
			cell.dataset.tip = _('Peak in the last day: ↓ %s, ↑ %s Mbit/s, against ↓ %s, ↑ %s Mbit/s (%s)').format(d.toFixed(1), u.toFixed(1), cap.down.toFixed(0), cap.up.toFixed(0), cap.src);
			dom.content(cell, `${pct(d, cap.down)} / ${pct(u, cap.up)}`);
		});

		return cell;
	},

	/* is interface n (or its DHCPv6 child) the router's default route */
	isUplink(n) {
		const cur = this.snap?.uplink?.iface?.interface;

		return !!cur && (n == cur || `${n}_6` == cur);
	},

	/*
	 * The ISP of a WAN row: the uplink's from cortex.isp status (the
	 * dashboard's), another WAN's looked up through its own device
	 * (cortex.isp wans, filled in when it answers), else that of a WAN on
	 * the same port (a provider's voice or IPTV VLAN next to its Internet
	 * one, which may not reach the Internet itself).
	 */
	ispOf(s, sibling) {
		const n = s['.name'];

		if (!this.live[n]?.up || !this.isp?.enabled)
			return null;
		if (this.isUplink(n) && this.isp.name)
			return this.isp;

		const w = [ n, `${n}_6`, `${n}6` ].map((x) => this.ispW?.[x]).filter((x) => x?.name)[0];

		if (w || sibling)
			return w || null;

		const port = wan.baseDev(s.device).split('.')[0];

		return port ? this.wans().filter((x) => x['.name'] != n && wan.baseDev(x.device).split('.')[0] == port)
			.map((x) => this.ispOf(x, true)).filter(Boolean)[0] || null : null;
	},

	ispCell(s) {
		if (!this.live[s['.name']]?.up || !this.isp?.enabled)
			return null;

		const cell = E('span', { 'class': 'u-isp' });
		const fill = () => {
			const isp = this.ispOf(s);

			if (!isp)
				return dom.content(cell, '-');

			const img = E('img', { 'class': 'u-isp-logo', 'alt': '', 'referrerpolicy': 'no-referrer', 'loading': 'lazy', 'width': 16, 'height': 16,
				'src': data.ispLogo(isp.asn) });

			img.addEventListener('error', () => img.remove());
			cell.dataset.tip = `AS${+isp.asn}`;
			dom.content(cell, [ isp.asn ? img : '', isp.name ]);
		};

		fill();
		/* the other WANs: asked once per page (every cell is filled at each
		 * answer); a lookup still running is asked again a little later */
		if (!this.isUplink(s['.name'])) {
			(this.ispFills ??= []).push(fill);
			if (!this.ispP) {
				const names = this.wans().map((x) => x['.name']).flatMap((x) => [ x, `${x}_6`, `${x}6` ]);
				const ask = () => L.resolveDefault(callIspWans(names), null).then((w) => {
					if (w) this.ispW = w;
					this.ispFills.forEach((f) => f());
					return w;
				});

				this.ispP = ask().then((w) => Object.values(w || {}).some((x) => x.pending) ? new Promise((ok) => setTimeout(ok, 12000)).then(ask) : null);
			}
		}

		return cell;
	},

	portName(dev) {
		return dev ? `${wanform.portLabel(dev)} (${dev})` : '-';
	},

	/*
	 * IT01/IT02, the 10.6 page: the WAN table (its header and Create New
	 * stay when nothing is configured; the LAN-gateway disclosure sits
	 * below it), the port table with each port's WAN assignment, then Flow
	 * Control and Automatic Speed Test. Offloading, fibre bring-up, speed
	 * test history and latency targets are under Advanced.
	 */
	list() {
		history.replaceState(null, '', location.pathname);
		const br = bridge.find();
		const isBr = (s) => !!br && s['.name'] == br.iface;
		/* Passthrough: the WAN's address belongs to the router behind */
		const pt = ptui.find();
		const isPt = (s) => !!pt && s['.name'] == pt.iface;
		const wans = this.wans();
		const gw = this.snap?.uplink;
		/* the uplink: the Internet Latency targets; another WAN: the
		 * failover probe's round trip through it (WAN Mode) */
		const lat = (s) => {
			const n = s['.name'];

			if (!this.live[n]?.up || isBr(s) || isPt(s))
				return null;
			if (this.isUplink(n)) {
				const t = this.lat?.targets?.filter((x) => x.enabled !== false && x.current != null)[0];

				return t ? `${Math.round(t.current)} ms` : null;
			}

			const m = (this.mwan?.wans || []).filter((w) => w.name == n && w.up && w.rtt != null)[0];

			return m ? `${Math.round(m.rtt)} ms` : null;
		};
		const cols = [
			[ _('ISP'), (s) => isBr(s) || isPt(s) ? null : this.ispCell(s) ],
			[ _('Name'), (s) => {
				const st = this.live[s['.name']];
				const el = set.status(st?.up, data.netLabel(s['.name']));
				const why = wan.downWhy(st);

				if (why) { el.append(E('span', { 'class': 'u-muted' }, [ ` · ${why[0]}` ])); el.dataset.tip = why[1]; }
				return el;
			} ],
			[ _('Interface'), (s) => isBr(s) ? _('Bridge') : TYPE[s.proto] || s.proto ],
			[ _('IPv4 Address'), (s) => isPt(s) ? this.pts?.address : (this.live[s['.name']]?.['ipv4-address'] || []).map((a) => a.address)[0] ],
			[ _('IPv6 Address'), (s) => {
				if (isBr(s)) return null;
				if (isPt(s)) return this.pts?.prefix;
				const n = s['.name'], ifs = [ this.live[`${n}6`], this.live[`${n}_6`], this.live[n] ].filter(Boolean);
				const a = ifs.flatMap((i) => i['ipv6-address'] || []).filter((x) => !data.isLinkLocal(x.address))[0];
				const p = ifs.flatMap((i) => i['ipv6-prefix'] || [])[0];

				return a ? a.address : p ? `${p.address}/${p.mask}` : (ifs.flatMap((i) => i['ipv6-address'] || [])[0] || {}).address;
			} ],
			[ _('Port'), (s) => {
				if (isBr(s)) return _('Bridge mode: %s').format(data.bridgeText(br));
				if (isPt(s)) return data.passthroughText(pt);
				const [ dev, vid ] = wan.baseDev(s.device).split('.');
				const u = wifiwan.uplink(s['.name']);

				return u ? `${_('WiFi')} · ${data.BAND[data.bandOf(uci.get('wireless', u.radio))] || u.radio}` :
					dev ? `${wanform.portLabel(dev)}${vid ? ` · VLAN ${vid}` : ''}` : null;
			} ],
			[ _('Uptime'), (s) => this.live[s['.name']]?.uptime ? data.fmtDuration(this.live[s['.name']].uptime) : null ],
			[ _('Peak Util.'), (s) => isBr(s) || isPt(s) ? null : this.peakUtil(s) ],
			[ _('Latency'), lat ]
		];
		const wanOf = (dev) => wans.filter((s) => wan.baseDev(s.device).split('.')[0] == dev).map((s) => data.netLabel(s['.name']))
			.concat(br && (br.lan || []).indexOf(dev) >= 0 ? [ _('Bridge mode (%s)').format(data.netLabel(br.iface)) ] : [])
			.concat(pt && (dev == pt.port || dev == pt.device.split('.')[0]) ? [ _('Passthrough (%s)').format(data.netLabel(pt.iface)) ] : []);
		const portRows = (this.snap?.ports || []);
		const advanced = this.advanced ??= !!location.hash;
		const adv = E('div', { 'class': 'u-it-adv', 'hidden': advanced ? null : '' }, [
			E('div', { 'id': 'u-offload' }, set.box(_('Flow Offloading'), 'cpu', this.offload(), null, 'internet-offload')),
			set.box(_('WAN Access'), 'globe', this.wanAccess(), null, 'internet-wan-access'),
			set.box(_('IPv6 Through the Router in Front'), 'shield', this.upstream6(), null, 'internet-upstream6'),
			/* speed test (package cortex-speedtest): only when it is installed */
			this.sched ? E('div', { 'id': 'u-speedtest' }, set.box(_('Speed Test'), 'gauge',
				speedtest.settings(set, this.sched, this.hist, () => ui.changes.init()), null, 'internet-speedtest')) : '',
			/* internet latency targets (package cortex-latency): applied at once, no Save & Apply */
			this.lat ? E('div', { 'id': 'u-latency' }, set.box(_('Internet Latency'), 'activity',
				latency.settings(set, this.lat), [ [ _('Dashboard'), L.url('admin/dashboard') ] ], 'internet-latency')) : '',
			set.links([ [ _('Interfaces (LuCI)'), L.url('admin/network/network') ], [ _('Diagnostics (LuCI)'), L.url('admin/network/diagnostics') ] ])
		]);
		const fold = E('button', { 'type': 'button', 'class': 'u-fold', 'aria-expanded': String(advanced), 'click': (ev) => {
			this.advanced = adv.hidden;
			adv.hidden = !adv.hidden;
			ev.currentTarget.setAttribute('aria-expanded', String(!adv.hidden));
		} }, [ _('Advanced'), data.icon('chevron-down') ]);
		const fc = E('span', { 'class': 'u-it-fc' }, [ '…' ]);

		/* Flow Control: Ethernet pause-frame negotiation, read from the WAN-capable ports */
		Promise.all(portRows.map((p) => data.devStatus(p.device))).then((all) => {
			const known = all.filter((d) => d?.['flow-control']);
			const on = known.filter((d) => d['flow-control'].autoneg).length;

			dom.content(fc, [ E('input', { 'type': 'checkbox', 'disabled': '', 'checked': known.length && on == known.length ? '' : null,
				'aria-label': _('Flow Control') }), ' ', E('span', { 'class': 'u-muted' }, [ known.length ?
				_('Pause frames are negotiated by the port hardware (%d of %d ports).').format(on, known.length) : _('Not reported by the ports.') ]) ]);
		});

		const rp = repeater.find();

		dom.content(this.root, [
			/* the WiFi repeater: not a WAN, so above the WAN list */
			rp ? rpui.box(rp, Object.values(this.live), () => this.editWifi(rp, true)) : rpui.pending(wifiwan.uplink(), Object.values(this.live)),
			/* Bridge mode: the fibre WAN passed to a LAN port, above the WAN list */
			br ? brui.box(br, this.snap) : '',
			/* Passthrough: this router dials, the router behind has the address */
			pt ? ptui.box(pt, this.pts, this.snap) : '',
			...wwui.clashBoxes(Object.values(this.live)),
			set.box(null, null, set.table(cols, wans.concat(br ? [ br.s ] : [], pt ? [ pt.s ] : []), (s) => isBr(s) ? brui.undo(br) : isPt(s) ? ptui.stop() : this.edit(s)), [ [ _('Create New'), () => this.edit(null) ],
				/* offered for a WAN on the fibre port */
				!br && !pt && bridge.candidate() ? [ _('Bridge Mode'), () => brui.turnOn(this.snap) ] : null,
				/* only when the router has it (package g2425g-passthrough) */
				!pt && ptui.candidate(this.pts) ? [ _('Passthrough'), () => ptui.turnOn(this.snap) ] : null ]),
			dns.editor(),
			/* failover / load balance (package cortex-multiwan) */
			this.mwan ? E('div', { 'id': 'u-multiwan' }, set.box(_('WAN Mode'), 'split', multiwan.settings(set, this.mwan,
				() => multiwan.status().then((m) => { this.mwan = m; this.list(); })), null, 'internet-multiwan')) : '',
			E('div', { 'class': 'u-it-ports' }, [
				set.table([
					[ _('Port'), (p) => p.label ],
					[ _('WAN Assignment'), (p) => wanOf(p.device).join(', ') || null ],
					[ _('Speed'), (p) => p.up ? data.linkSpeed(p.speed) : null ],
					[ _('Connection'), (p) => p.up ? _('Connected') : _('Not Connected') ]
				], portRows),
				E('div', { 'class': 'u-frow' }, [ E('div', { 'class': 'u-flabel' }, [ _('Flow Control') ]), fc ]),
				E('div', { 'class': 'u-frow' }, [ E('div', { 'class': 'u-flabel' }, [ _('Automatic Speed Test') ]), E('span', { 'class': 'u-it-fc' }, [
					E('input', { 'type': 'checkbox', 'disabled': '', 'checked': this.sched?.enabled ? '' : null, 'aria-label': _('Automatic Speed Test') }), ' ',
					E('span', { 'class': 'u-muted' }, [ this.sched ? (this.sched.enabled ? _('Scheduled. Change it under Advanced › Speed Test.') : _('Off. Turn it on under Advanced › Speed Test.')) :
						_('The speed test is not installed.') ]) ]) ])
			]),
			wans.length || rp || br || pt ? '' : set.info([ _('No Internet connection is configured on this router.'),
				gw ? _('It reaches the Internet through %s on %s.').format(gw.gateway, data.netLabel(gw.iface.interface)) : '' ].filter(Boolean).join(' ')),
			set.info(_('Per-provider WAN SLA and utilization history are unavailable. Live interface information and speed-test results are shown separately.')),
			fold,
			adv
		]);
	},

	/*
	 * WAN Access: the web interface (HTTPS, port 443) reachable from the
	 * Internet, separately over IPv4 and IPv6: firewall rules cortex_wan_web4 /
	 * cortex_wan_web6 (src wan, tcp 443, ACCEPT, family ipv4 / ipv6). Plain
	 * HTTP and the web terminal stay LAN-only.
	 */
	/*
	 * A 4G/5G modem or router in front with its own firewall drops Internet
	 * IPv6 to this router, so the Dynamic DNS name does not answer even with
	 * WAN Access on. For an OpenWrt one, this signs in over SSH once and
	 * adds a rule there that lets IPv6 through to this router only (found
	 * by its MAC address, so it follows a new address). The password is
	 * used for that one call and never stored.
	 */
	upstream6() {
		const f = new set.Form();
		const msg = E('div', { 'class': 'u-fhelp', 'role': 'status', 'style': 'margin-top:8px' });
		const say = (nodes, bad) => { msg.style.color = bad ? 'var(--u-red)' : ''; dom.content(msg, nodes); };
		const gw = (uci.get('network', 'wan', 'gateway')) || '';

		f.input('host', _('Router Address'), gw, { placeholder: '192.168.1.1',
			help: _('The LAN address of the modem or router this one is connected to (its web page address).') });
		f.input('user', _('SSH User'), 'root', {});
		f.input('pass', _('SSH Password'), '', { password: true,
			help: _('Used once to sign in, never stored. Works with OpenWrt (22.03 or newer) on the router in front; other modems are not supported yet.') });

		/* the gateway from the live WAN status when the WAN uses DHCP */
		set.ifaces().then((l) => {
			const s = (l || []).find((x) => x.interface == 'wan');
			const nh = (s?.route || []).find((r) => r.target == '0.0.0.0' && r.nexthop)?.nexthop;
			const el = [ ...f.node.querySelectorAll('input') ].find((i) => i.getAttribute('aria-label') == _('Router Address'));
			if (nh && el && !el.value) el.value = nh;
		});

		const show = (r) => {
			if (!r?.ok) return say([ r?.error || _('No answer.') ], true);
			if (r.kind == 'openwrt-fw3') return say([ _('This OpenWrt is older than 22.03 (firewall3): not supported yet.') ], true);
			if (r.kind != 'openwrt') return say([ _('This router does not run OpenWrt: not supported yet. Allow incoming IPv6 to this router (or its port 443) in its own settings.') ], true);
			const fp = r.fingerprint ? E('div', { 'class': 'u-muted' }, [ _('SSH key of the router in front: %s').format(r.fingerprint) ]) : '';
			if (!r.installed) return say([ _('Not set up on the router in front.'), fp ]);
			say([ _('Set up: Internet IPv6 reaches this router through the router in front (zone %s).').format(r.zone || '-'),
				(r.allowed || []).length ? E('div', {}, [ _('Allowed now: %s').format(r.allowed.join(', ')) ]) : '', fp ]);
		};
		const run = (action) => async (ev) => {
			const v = f.values();
			if (!v.host || !v.pass) return say([ _('Enter the router address and the SSH password.') ], true);
			if (action == 'remove' && !confirm(_('Remove the IPv6 rule from the router in front?'))) return;
			ev.target.disabled = true;
			say([ action == 'install' ? _('Signing in and setting up…') : action == 'remove' ? _('Removing…') : _('Checking…') ]);
			try {
				show(await callUpstream6(action, v.host.trim(), (v.user || 'root').trim(), v.pass));
			} catch (e) {
				say([ e.message || String(e) ], true);
			} finally { ev.target.disabled = false; }
		};
		const b = (label, action, cls) => E('button', { 'type': 'button', 'class': `btn${cls ? ` ${cls}` : ''}`, 'click': run(action) }, [ label ]);

		return [
			E('p', { 'class': 'u-muted', 'style': 'margin:0 0 12px' }, [
				_('If this router is behind a 4G/5G modem or another router, that one\'s firewall usually blocks IPv6 from the Internet, so Dynamic DNS and WAN Access over IPv6 do not answer. For an OpenWrt modem this adds a rule there that lets IPv6 through to this router only. It keeps working when this router gets a new address, and survives firmware updates of the router in front, but not its factory reset.') ]),
			f.node,
			E('div', { 'class': 'u-slinks' }, [ b(_('Set Up'), 'install', 'cbi-button-positive important'), b(_('Check'), 'status'), b(_('Remove'), 'remove', 'cbi-button-negative') ]),
			msg
		];
	},

	wanAccess() {
		const rid = { 4: 'cortex_wan_web4', 6: 'cortex_wan_web6' };
		const on = (v) => { const r = uci.get('firewall', rid[v]); return !!r && r.enabled != '0'; };
		const nopw = !!document.getElementById('u-nopw');
		const f = new set.Form();
		const msg = E('span', { 'class': 'u-ebar-msg' });
		const btn = E('button', { 'type': 'button', 'class': 'btn' }, [ _('Save') ]);

		f.check('v4', _('IPv4'), on(4), _('Allow the web interface from the Internet over IPv4'), {
			help: _('Reachable at https://<WAN IPv4 address>. Works only with a public IPv4 address (not behind CGNAT or another router without a port forward).') });
		f.check('v6', _('IPv6'), on(6), _('Allow the web interface from the Internet over IPv6'), {
			help: _('Reachable at https://[<router IPv6 address>] or a Dynamic DNS name with an AAAA record.') });

		btn.addEventListener('click', () => {
			const v = f.values();
			msg.className = 'u-ebar-msg';
			if (v.v4 == on(4) && v.v6 == on(6)) { dom.content(msg, _('Nothing changed.')); return; }
			/* never open the router to the Internet without a password */
			if (nopw && ((v.v4 && !on(4)) || (v.v6 && !on(6)))) {
				dom.content(msg, _('Set an administrator password first (Settings › Management).'));
				msg.className = 'u-ebar-msg u-bad';
				return;
			}

			[ 4, 6 ].forEach((n) => {
				const want = v[`v${n}`], sid = rid[n];
				if (!want) { if (uci.get('firewall', sid)) uci.remove('firewall', sid); return; }
				if (!uci.get('firewall', sid)) uci.add('firewall', 'rule', sid);
				set.put('firewall', sid, 'name', `Allow-Cortex-Web-WAN-IPv${n}`);
				set.put('firewall', sid, 'src', set.WAN_ZONE);
				set.put('firewall', sid, 'proto', 'tcp');
				/* the HTTPS web interface only: never the web terminal (ttyd,
				   7681), a root login prompt */
				set.put('firewall', sid, 'dest_port', '443');
				set.put('firewall', sid, 'family', `ipv${n}`);
				set.put('firewall', sid, 'target', 'ACCEPT');
				set.put('firewall', sid, 'enabled', null);
			});

			btn.disabled = true;
			uci.save().then(() => ui.changes.init()).then(() => {
				dom.content(msg, _('Staged. Use Save & Apply to apply it.'));
				msg.className = 'u-ebar-msg u-ok';
			}, (e) => {
				dom.content(msg, e.message);
				msg.className = 'u-ebar-msg u-bad';
			}).finally(() => { btn.disabled = false; });
		});
		f.refresh();

		return [
			nopw ? E('div', { 'class': 'u-sinfo warn' }, [ data.icon('triangle-alert'), E('span', {}, [ _('No administrator password is set: anyone could sign in from the Internet. WAN access can be turned on once one is set (Settings › Management).') ]) ]) : '',
			set.info(_('Only the HTTPS web page (port 443) is opened. Use a strong password; for regular remote use, Tailscale is safer.')),
			f.node,
			E('div', { 'class': 'u-frow' }, [ E('div', { 'class': 'u-flabel' }), E('div', { 'class': 'u-sacts' }, [ btn, msg ]) ])
		];
	},

	/*
	 * Flow offloading (firewall defaults): off, software (an nftables
	 * flowtable: after its first packets a connection skips the firewall
	 * rules and the routing lookup) or hardware (the same flowtable with
	 * "flags offload": the frame engine's PPE forwards the flow). Hardware
	 * needs the PPE (econet_eth en75_ppe=1, cortex.hw offload); when it is
	 * off, fw4 falls back to the software flowtable by itself. Off is
	 * written as '0', and any choice here also sets the marker
	 * system.g2425g_ppe_default, so the image default (uci-defaults
	 * 96-g2425g-ppe, which waits for a boot with the PPE loaded) never
	 * overrides it.
	 */
	offload() {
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
	},

	/* Fibre (GPON): link state, identity and progress, read-only */
	fibre() { return null; },

	/*
	 * GPON identity override (/etc/config/g2425g-gpon, package g2425g-gpon):
	 * what the owner types, staged like any form. The fields are blank by
	 * default and never filled from the unit's own identity; the PLOAM
	 * password and the LOID password are password fields. The fibre link
	 * uses it the next time it registers. The fields and their formats are
	 * cortex/set.js's (gponIdFields), shared with the setup wizard.
	 */
	ponIdentity() { return null; },

	/* masked serial with a Show/Hide toggle; the full value is fetched on demand only */
	serial(masked) {
		if (!masked)
			return _('Not set');

		const val = E('span', { 'class': 'u-mono' }, [ masked ]);
		const label = (shown) => [ data.icon(shown ? 'eye-off' : 'eye'), shown ? _('Hide') : _('Show') ];
		const btn = E('button', { 'type': 'button', 'class': 'u-link u-reveal', 'aria-pressed': 'false' }, label(false));

		btn.addEventListener('click', () => {
			if (btn.getAttribute('aria-pressed') == 'true') {
				val.textContent = masked;
				btn.setAttribute('aria-pressed', 'false');
				dom.content(btn, label(false));
				return;
			}

			hw.gponSerial().then((s) => {
				if (!s) return;
				val.textContent = s;
				btn.setAttribute('aria-pressed', 'true');
				dom.content(btn, label(true));
			});
		});

		return E('span', {}, [ val, btn ]);
	},

	edit(s) {
		const n = s ? s['.name'] : null;

		if (n && wifiwan.isUplink(n))
			return this.editWifi(wifiwan.uplink(n));

		if (s && EDITABLE.indexOf(s.proto) < 0) {
			cui.drawer(data.netLabel(n), () => E('div', {}, [
				set.info(_('The %s connection uses %s. Manage it in the full interface settings.').format(data.netLabel(n), TYPE[s.proto] || s.proto)),
				set.links([ [ _('Interface settings'), L.url('admin/network/network') ] ])
			]));
			return;
		}

		const port = wan.baseDev(s?.device).split('.')[0];
		const br = L.toArray(this.bridge()?.ports);
		const ports = new Set(this.ports);
		if (port) ports.add(port);

		const { form: f, before } = wanform.build(s, {
			ports, br: false, pon: false, ponTx: data.fibreInstalled(this.gst),
			/* the newest speed test, for the Smart Queues rates */
			speed: (this.hist || []).filter((r) => r.down > 0 && r.up > 0).sort((a, b) => b.time - a.time)[0],
			up: (p) => this.snap?.ports?.find((x) => x.device === p)?.up,
			guarded: (p) => p && p !== port ? vui.wanGuard(this.snap, p) : null
		});

		if (n) {
			let gone = false;	/* only a removal changes the list behind the drawer */

			cui.drawer(data.netLabel(n), (close) => set.editor({
				form: f,
				back: () => { close(); if (gone) this.list(); },
				saved: () => { close(); this.list(); },
				save: (v) => this.save(n, v, before),
				remove: () => { gone = true; return this.remove(n); },
				removeLabel: _('Remove Connection'),
				removeText: _('Remove the Internet connection %s?').format(data.netLabel(n))
			}));
			return;
		}

		this.newPage('port', set.editor({
			creating: true,
			setup: true,
			applyLabel: _('Create Connection'),
			note: _('If applying this connection cuts off access to the router, it rolls the changes back.'),
			form: f,
			back: () => this.list(),
			save: (v) => this.save(null, v, before)
		}));
	},

	/*
	 * A new connection: the page title, the choice of a port (Ethernet or
	 * fibre) or WiFi, and the editor of the one chosen. WiFi is offered
	 * when the router has a radio; one WiFi connection per router.
	 */
	newPage(kind, body) {
		const radios = wifiwan.radios().length > 0;
		const up = wifiwan.uplink() || repeater.find();
		const k = new set.Form();

		k.cards('kind', _('Connect Through'), kind, [
			[ 'port', _('A port'), _('A cable to a modem or ONT'), 'cable' ],
			[ 'wifi', _('WiFi'), up ? _('Already set up: %s').format(up.s.ssid || data.netLabel(up.net)) : radios ? _('Join another WiFi network') : _('This router has no WiFi radio'), 'wifi', !radios || !!up ]
		]);
		k.node.addEventListener('cortex-form-change', () => {
			const v = k.values().kind;

			if (v != kind) v == 'wifi' ? this.editWifi(null) : this.edit(null);
		});

		dom.content(this.root, E('div', { 'class': 'u-editor u-setup-editor' }, [
			E('div', { 'class': 'u-ehead' }, [
				E('button', { 'type': 'button', 'class': 'u-back', 'click': () => this.list(), 'aria-label': _('Back') }, [ data.icon('chevron-left') ]),
				E('h2', {}, [ _('Set Up Internet') ])
			]),
			k.node,
			body
		]));
	},

	/* the WiFi connection: uplink u in the drawer (rep: u is the repeater,
	   repeater.find()), or a new one on the page */
	editWifi(u, rep) {
		const devs = wifiwan.radios();

		if (!devs.length && !u)
			return this.newPage('wifi', wwui.noRadios());

		return Promise.all([ set.radios(), chanai.status(), Promise.all(devs.map((d) => set.freqs(d.name))) ]).then(([ rinfo, ai, fl ]) => {
			const freqs = {};

			devs.forEach((d, i) => freqs[d.name] = fl[i] || []);

			const { form: f, save } = wwui.build(u, { rinfo, ai, freqs, repeater: !!rep,
				extend: () => rpui.extend(u, Object.values(this.live)) });

			/* a repeater is stopped or removed from its box (repeaterui.undo()),
			   which picks the apply that keeps the router reachable */
			if (u && rep) {
				cui.drawer(_('WiFi Repeater'), (close) => set.editor({
					form: f,
					back: () => close(),
					saved: () => { close(); this.list(); },
					save: save
				}));
				return;
			}

			if (u) {
				let gone = false;

				cui.drawer(data.netLabel(u.net), (close) => set.editor({
					form: f,
					back: () => { close(); if (gone) this.list(); },
					saved: () => { close(); this.list(); },
					save: save,
					remove: () => { gone = true; wanform.removeExtras(u.net); wifiwan.remove(u); },
					removeLabel: _('Remove Connection'),
					removeText: _('Remove the WiFi Internet connection to %s? This router\'s own WiFi stays as it is.').format(u.s.ssid || data.netLabel(u.net))
				}));
				return;
			}

			this.newPage('wifi', set.editor({
				creating: true,
				setup: true,
				applyLabel: _('Connect'),
				note: _('Set this up over a cable or the other band: applying restarts the WiFi on the band you pick. If this page then cannot reach the router, it goes back to the previous settings by itself after %d seconds.').format(L.env.apply_rollback || 90),
				form: f,
				back: () => this.list(),
				save: save
			}));
		});
	},

	save(n, v, before) {
		return wanform.save(n, v, this.ports, before);
	},

	remove(n) {
		wanform.removeExtras(n);
		return wan.remove(n, this.ports);
	},

	handleSave: null,
	handleSaveApply: null,
	handleReset: null
});
