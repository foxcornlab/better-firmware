'use strict';
'require baseclass';
'require uci';
'require cortex.set as set';

const profiles = {
	public: ['1.1.1.1', '8.8.8.8'],
	adguard: ['94.140.14.14', '94.140.15.15']
};
const scoped = s => /^\/(?!#\/)/.test(s);
const servers = raw => Array.isArray(raw) ? raw : raw ? [raw] : [];
const validAddress = s => set.isIp(s) && !/[%#\s]/.test(s) &&
	!['0.0.0.0', '::', '127.0.0.1', '::1'].includes(s);
const equals = (a, b) => a.length == b.length && a.every((s, i) => s == b[i]);

return baseclass.extend({
	editor() {
		const dns = uci.sections('dhcp', 'dnsmasq');
		if (dns.length != 1) {
			return set.box(_('DNS resolver'), 'globe', [
				E('p', {}, [ _('Use Advanced LuCI to edit DNS when there is not exactly one dnsmasq instance.') ])
			]);
		}
		const conf = dns[0];
		const previous = servers(conf.server).filter(s => !scoped(s));
		const prefill = previous.filter(validAddress);
		const preset = conf.noresolv == '1' ?
			Object.keys(profiles).find(k => equals(previous, profiles[k])) || 'custom' :
			previous.length ? 'custom' : 'automatic';
		const f = new set.Form();
		const custom = v => v.profile == 'custom';
		f.select('profile', _('DNS profile'), preset, [
			['public', _('Cloudflare + Google')],
			['adguard', _('AdGuard DNS')],
			['custom', _('Custom DNS')],
			['automatic', _('Automatic (network-provided)')]
		]);
		f.text('', _('Cloudflare 1.1.1.1 first, then Google 8.8.8.8.'), { show: v => v.profile == 'public' });
		f.text('', _('AdGuard filters ads and trackers: 94.140.14.14 and 94.140.15.15.'), { show: v => v.profile == 'adguard' });
		f.input('primary', _('Primary DNS server'), prefill[0] || '', {
			show: custom, validate: v => validAddress(v) ? null : _('Enter a valid IPv4 or IPv6 address.')
		});
		f.input('secondary', _('Alternate DNS server (optional)'), prefill[1] || '', {
			show: custom, validate: (v, a) => !v || (validAddress(v) && v.toLowerCase() != a.primary.toLowerCase())
				? null : _('Enter a different IPv4 or IPv6 address, or leave this blank.')
		});
		f.text('', _('Use the DNS servers supplied by active network connections.'), { show: v => v.profile == 'automatic' });
		return E('div', { 'class': 'c6-dns-profile' }, [set.box(_('DNS resolver'), 'globe', [
			E('p', { 'class': 'u-muted' }, [
				_('Used by devices that ask this router for DNS. Device-level DNS or Private DNS can bypass this choice. Public profiles use standard DNS, not encrypted DNS.')
			]),
			set.editor({ flat: true, form: f, save: v => {
				const sid = conf['.name'];
				const local = servers(uci.get('dhcp', sid, 'server')).filter(scoped);
				const auto = v.profile == 'automatic';
				const upstream = auto ? [] : profiles[v.profile] || [v.primary, v.secondary].filter(Boolean);
				set.put('dhcp', sid, 'server', [...local, ...upstream]);
				set.put('dhcp', sid, 'noresolv', auto ? null : '1');
				set.put('dhcp', sid, 'strictorder', auto ? null : '1');
				set.put('dhcp', sid, 'allservers', null);
			}})
		])]);
	}
});
