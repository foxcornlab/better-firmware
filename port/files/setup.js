'use strict';
'require view';
'require rpc';
'require uci';
'require ui';
'require dom';
'require cortex.set as set';
'require cortex.setup-location as locationData';

const status = rpc.declare({ object: 'cortex.setup', method: 'status', expect: { '': {} } });
const stampKey = 'c6.setup.pending';
const ADMIN = 0, REGION = 1, INTERNET = 2, WIFI = 3, REVIEW = 4;
const steps = [ _('Administrator'), _('Region & time'), _('Internet'), _('Wi-Fi'), _('Review') ];
const canonical = name => locationData.aliases[name] ?? name;
const formatZone = name => name.replace(/_/g, ' ');
const protocolNames = { keep: _('Keep current settings'), dhcp: _('Automatic IP (DHCP)'), pppoe: _('PPPoE') };

return view.extend({
	handleSave: null,
	handleSaveApply: null,
	handleReset: null,

	async load() {
		const [st, , countries, zones] = await Promise.all([
			status(), uci.load(['cortex', 'network', 'wireless', 'system']), set.countries(),
			set.timezones(), set.useStyles()
		]);
		this.countryChoices = set.countryChoices(countries);
		this.zones = Object.fromEntries(Object.entries(zones ?? {}).filter(([, rule]) => typeof rule?.tzstring == 'string' && rule.tzstring));
		this.system = uci.sections('system', 'system')[0];
		this.locationOptions = this.locations();
		try { this.browserZone = Intl.DateTimeFormat().resolvedOptions().timeZone; } catch (_) {}
		const saved = uci.get('cortex', 'setup', 'country');
		const radio = st.done ? uci.sections('wireless', 'wifi-device')[0]?.country : null;
		const exact = this.locationOptions.filter(([country]) => locationData.regions[country]?.includes(this.browserZone));
		const related = this.locationOptions.filter(([country]) => locationData.regions[country]?.some(z => canonical(z) == canonical(this.browserZone)));
		this.initialCountry = [ saved, radio, exact.length == 1 ? exact[0][0] : related.length == 1 ? related[0][0] : '' ]
			.find(country => this.locationOptions.some(([code]) => code == country)) || '';
		return st;
	},

	locations() {
		const labels = Object.fromEntries(this.countryChoices);
		let display;
		try { display = new Intl.DisplayNames(undefined, { type: 'region' }); } catch (_) {}
		return Array.from(new Set([...Object.keys(locationData.regions), ...Object.keys(labels)])).map(code => [
			code, display?.of(code) || labels[code] || locationData.names[code] || code
		]).sort((a, b) => a[1].localeCompare(b[1]));
	},

	zoneChoices(country) {
		const possible = (locationData.regions[country] ?? []).flatMap(zone => {
			const known = this.zones[zone] ? zone : this.zones[canonical(zone)] ? canonical(zone) : null;
			return known ? [[known, zone]] : [];
		});
		const byRule = new Map();
		for (const [known, label] of possible) if (!byRule.has(known)) byRule.set(known, label);
		return (byRule.size ? [...byRule] : Object.keys(this.zones).map(z => [z, z]))
			.map(([key, name]) => [key, formatZone(name)]).sort((a, b) => a[1].localeCompare(b[1]));
	},

	zoneSuggestion(choices, oldZone) {
		const pick = name => name && (choices.find(([key]) => key == name)?.[0] ||
			choices.find(([key]) => canonical(key) == canonical(name))?.[0]);
		return pick(oldZone) || pick(this.browserZone) || (choices.length == 1 ? choices[0][0] : '');
	},

	render(st) {
		this.root = E('div', { 'class': 'u-set u-wiz-page c6-first-run' });
		this.wan = uci.get('network', 'wan');
		this.aps = uci.sections('wireless', 'wifi-iface').filter(s =>
			s['.name'] == 'default_' + s.device && s.mode == 'ap' && (s.network == 'lan' || (Array.isArray(s.network) && s.network.length == 1 && s.network[0] == 'lan')) &&
			uci.get('wireless', s.device)?.['.type'] == 'wifi-device');
		this.adminSet = st.password_set === true;
		this.busy = false;
		this.applying = false;
		this.ready = false;
		this.notice = '';
		try {
			const pending = sessionStorage.getItem(stampKey);
			sessionStorage.removeItem(stampKey);
			if (pending && st.done === true && pending == uci.get('cortex', 'setup', 'stamp'))
				this.ready = true;
			else if (pending)
				this.notice = _('Setup was not confirmed. The administrator password, if set, is still active. Check the connection and try again.');
		} catch (_) {}
		this.idx = this.adminSet ? REGION : ADMIN;
		this.forms = [];
		this.draw();
		return this.root;
	},

	form() {
		if (this.forms[this.idx]) return this.forms[this.idx];
		const f = new set.Form(buf => {
			const values = buf.values();
			for (const row of buf.rows) {
				if (!row.row.classList.contains('u-invalid')) continue;
				const error = !row.off && row.validate?.(values[row.key], values);
				dom.content(row.err, error || '');
				row.row.classList.toggle('u-invalid', !!error);
			}
		});
		if (this.idx == ADMIN) {
			f.input('admin', _('New administrator password'), '', { password: true, trim: false, validate: set.vAdminPw });
			f.input('again', _('Confirm administrator password'), '', { password: true, trim: false, validate: (v, a) =>
				v == a.admin ? null : _('The passwords do not match.') });
		}
		if (this.idx == REGION) {
			f.select('country', _('Country or region'), this.initialCountry, [
				['', _('Select your location')], ...this.locationOptions
			], { validate: v => this.locationOptions.some(([code]) => code == v) ? null : _('Select where this router is used.') });
			if (this.system && Object.keys(this.zones).length) {
				let active = this.initialCountry;
				const choices = this.zoneChoices(active);
				const prior = this.system.zonename;
				const options = list => [['', _('Select your time zone')], ...list];
				const z = f.select('zone', _('Time zone'), this.zoneSuggestion(choices, prior), options(choices), {
					validate: v => this.zones[v] ? null : _('Select your time zone.')
				});
				const refreshValidation = f.onchange;
				f.onchange = buf => {
					const country = buf.values().country;
					if (country != active) {
						active = country;
						const list = this.zoneChoices(country), suggested = this.zoneSuggestion(list);
						dom.content(z.ctl, options(list).map(([value, label]) =>
							E('option', {value}, [label])));
						z.ctl.value = suggested;
					}
					refreshValidation?.(buf);
				};
			} else {
				f.text('', _('The time zone list is unavailable. You can set the time zone later in Settings → Management.'));
			}
		}
		if (this.idx == INTERNET) {
			const ppp = v => v.proto == 'pppoe';
			const canClone = v => this.wan?.device == 'wan' && v.proto != 'keep';
			const choices = this.wan?.['.type'] == 'interface' && this.wan.device ?
				Object.entries(protocolNames) : [ ['keep', protocolNames.keep] ];
			f.select('proto', _('Internet connection type'), 'keep', choices);
			f.input('username', _('PPPoE username'), '', { show: ppp,
				validate: v => v.trim() && !/[\x00-\x1f\x7f]/.test(v) ? null : _('Enter the username from your provider.') });
			f.input('password', _('PPPoE password'), '', { password: true, trim: false, show: ppp,
				validate: v => v && !/[\x00-\x1f\x7f]/.test(v) ? null : _('Enter the password from your provider.') });
			f.input('mtu', _('PPPoE MTU (optional)'), '', {
				show: ppp, placeholder: _('Automatic'),
				help: _('Enter the MTU from your provider or previous router. Leave blank to keep the current setting or use the default.'),
				validate: v => !v || (/^[0-9]{4}$/.test(v) && +v >= 1280 && +v <= 1492)
					? null : _('Enter a whole number from 1280 to 1492, or leave it blank.')
			});
			f.input('mac', _('WAN MAC address (optional)'), '', {
				show: canClone, placeholder: '02:00:00:00:00:01',
				validate: v => !v || (/^(?:[\da-f]{2}:){5}[\da-f]{2}$/i.test(v) &&
					!(parseInt(v.slice(0, 2), 16) & 1) && v != '00:00:00:00:00:00')
					? null : _('Enter a valid unicast MAC address, or leave it blank.')
			});
		}
		if (this.idx == WIFI) {
			f.check('enable', _('Set up Wi-Fi now'), false);
			const enabled = v => v.enable && this.countryChoices.some(([code]) => code == this.forms[REGION]?.values().country);
			f.input('ssid', _('Wi-Fi name'), '', { show: enabled, validate: set.vSSID });
			f.input('key', _('Wi-Fi password'), '', { show: enabled, password: true, trim: false, validate: v =>
				/^[\x20-\x7e]{8,63}$/.test(v) ? null : _('Use 8–63 printable characters for the Wi-Fi password.') });
		}
		return (this.forms[this.idx] = f);
	},

	draw() {
		const titles = [ _('Secure your router'), _('Set your region and time'), _('Connect to your provider'), _('Create your Wi-Fi network'), _('Review and finish') ];
		const help = [ _('Set the password for this router’s admin page. It is separate from your provider and Wi-Fi passwords.'),
			_('Choose where the router will be used. We suggest a time zone from your device when it matches the region. You can change it here. The clock will sync online once connected.'),
			_('Choose PPPoE if your provider gave you a username and password. Enter a WAN MAC address only if your provider requires one. For VLAN tagging or a static IP, keep the current settings here and use Settings → Internet.'),
			_('Use the location where the router operates. You can leave the radio settings as they are and set up Wi-Fi later.'),
			_('Keep the Ethernet cable connected. Settings are rolled back if this browser can’t reconnect to the router to confirm them.') ];
		const i = this.idx, f = this.ready || i == REVIEW ? null : this.form();
		if (f) f.refresh();
		const wan = this.forms[INTERNET]?.values().proto ?? 'keep', wifi = this.forms[WIFI]?.values();
		const loc = this.forms[REGION]?.values();
		const wifiReady = this.aps.length && this.countryChoices.some(([code]) => code == loc?.country);
		const msg = E('p', { 'role': 'status', 'class': 'u-muted' }, [ this.notice || '' ]);
		const action = E('button', { 'class': 'btn cbi-button-positive important', 'type': 'button',
			'click': () => this.next(action, msg) }, [ i == REVIEW ? _('Apply and finish') : i == ADMIN ? _('Set password and continue') : _('Continue') ]);
		dom.content(this.root, E('div', { 'class': 'u-wiz' }, [
			E('aside', { 'class': 'u-wiz-side' }, [
				E('div', { 'class': 'u-wiz-brand' }, [ _('Better Firmware setup') ]),
				E('ol', { 'class': 'u-wiz-steps', 'aria-label': _('Setup steps') }, steps.map((name, n) =>
					E('li', { 'class': n == i ? 'cur' : n < i ? 'done' : null, 'aria-current': n == i ? 'step' : null },
						[ E('button', { 'type': 'button', 'disabled': '', 'tabindex': '-1' }, [ E('span', { 'class': 'u-wiz-dot' }, [ String(n + 1) ]), name ]) ])))
			]),
			E('section', { 'class': 'u-wiz-main', 'aria-labelledby': 'u-wiz-title' }, [
				E('div', { 'class': 'u-wiz-prog' }, [
					E('span', {}, [ this.ready ? _('Complete') : _('Step %d of %d').format(i + 1, steps.length) ]),
					E('div', { 'class': 'u-wiz-bar', 'aria-hidden': 'true' }, [
						E('i', { 'style': `width:${this.ready ? 100 : ((i + 1) / steps.length) * 100}%` })
					])
				]),
				E('div', { 'class': 'u-wiz-head' }, [ E('h2', { 'id': 'u-wiz-title', 'tabindex': '-1' }, [ this.ready ? _('Setup saved') : titles[i] ]) ]),
				E('div', { 'class': 'u-wiz-body' }, this.ready ? [
					E('p', {}, [ _('Setup is saved. Check WAN status on the dashboard; a saved configuration does not confirm that your provider has connected.') ]),
					E('a', { 'class': 'btn cbi-button-positive', 'href': L.url('admin/dashboard') }, [ _('Open dashboard') ])
				] : [
					E('p', { 'class': 'u-muted' }, [ help[i] ]),
					i == WIFI && !wifiReady
						? E('p', {}, [ _('Wi-Fi setup is unavailable for the selected region. Leave Wi-Fi unchanged, or go back and check the region.') ]) : f?.node ?? '',
					i == REVIEW ? E('ul', {}, [
						E('li', {}, [ _('Administrator password is set.') ]),
						E('li', {}, [ _('Region: %s').format(this.locationOptions.find(([code]) => code == loc?.country)?.[1] || '') ]),
						loc?.zone ? E('li', {}, [ _('Time zone: %s').format(formatZone(loc.zone)) ]) : '',
						E('li', {}, [ _('Internet: %s').format(protocolNames[wan]) ]),
						wan == 'pppoe' && this.forms[INTERNET]?.values().mtu
							? E('li', {}, [ _('PPPoE MTU: %s').format(this.forms[INTERNET].values().mtu) ]) : '',
						wan != 'keep' && this.forms[INTERNET]?.values().mac ? E('li', {}, [ _('WAN MAC override entered.') ]) : '',
						E('li', {}, [ wifiReady && wifi?.enable ? _('Wi-Fi: %s').format(wifi.ssid) : _('Wi-Fi settings unchanged.') ])
					]) : '',
					msg,
					E('div', { 'class': 'button-row' }, [
						i > REGION ? E('button', { 'type': 'button', 'class': 'btn', 'click': () => {
							if (!this.busy && !this.applying) { this.idx--; this.notice = ''; this.draw(); }
						} }, [ _('Back') ]) : '', action
					])
				])
			])
		]));
		this.root.querySelector('h2')?.focus();
	},

	async next(button, msg) {
		if (this.busy || this.applying) return;
		const f = this.forms[this.idx];
		if (f && !f.validate()) return;
		this.busy = true;
		button.disabled = true;
		try {
			if (!this.idx) {
				if (!await set.setPassword('root', f.values().admin))
					throw new Error(_('The administrator password could not be set.'));
				this.adminSet = true;
				this.forms[0] = null;
			}
			if (this.idx < REVIEW) {
				this.idx++;
				this.notice = '';
				this.draw();
				return;
			}
			if (!this.adminSet)
				throw new Error(_('Set the administrator password before finishing.'));
			const wan = this.forms[INTERNET].values(), wifi = this.forms[WIFI].values(), loc = this.forms[REGION].values();
			const pending = await uci.changes();
			if (Object.values(pending ?? {}).some(changes => changes.length))
				throw new Error(_('Apply or discard other pending changes before finishing setup, then reload this page.'));
			if (wan.proto != 'keep') {
				uci.set('network', 'wan', 'proto', wan.proto);
				if (wan.proto == 'pppoe') {
					uci.set('network', 'wan', 'username', wan.username.trim());
					uci.set('network', 'wan', 'password', wan.password);
					uci.set('network', 'wan', 'ipv6', 'auto');
					if (wan.mtu)
						uci.set('network', 'wan', 'mtu', wan.mtu);
				} else {
					['username', 'password', 'ipaddr', 'netmask', 'gateway'].forEach(k => uci.unset('network', 'wan', k));
				}
				if (wan.mac && this.wan.device == 'wan') {
					const original = uci.sections('network', 'device').find(d => d.name == 'wan');
					const sid = original?.['.name'] ?? uci.add('network', 'device');
					uci.set('network', sid, 'name', 'wan');
					uci.set('network', sid, 'macaddr', wan.mac.toLowerCase());
				}
			}
			if (wifi.enable && this.aps.length && this.countryChoices.some(([code]) => code == loc.country)) {
				for (const ap of this.aps) {
					uci.set('wireless', ap.device, 'country', loc.country);
					uci.set('wireless', ap.device, 'disabled', '0');
					for (const [k, v] of Object.entries({ ssid: wifi.ssid, encryption: 'psk2', key: wifi.key, disabled: '0' }))
						uci.set('wireless', ap['.name'], k, v);
				}
			}
			if (!uci.get('cortex', 'setup')) uci.add('cortex', 'setup', 'setup');
			uci.set('cortex', 'setup', 'country', loc.country);
			if (this.system && this.zones[loc.zone]) {
				uci.set('system', this.system['.name'], 'zonename', loc.zone);
				uci.set('system', this.system['.name'], 'timezone', this.zones[loc.zone].tzstring);
			}
			const stamp = String(Date.now());
			uci.set('cortex', 'setup', 'done', '1');
			uci.set('cortex', 'setup', 'stamp', stamp);
			await uci.save();
			try { sessionStorage.setItem(stampKey, stamp); } catch (_) {}
			await ui.changes.init();
			this.applying = true;
			ui.changes.apply(true);
			return;
		} catch (err) {
			dom.content(msg, err.message || _('Could not save setup.'));
		} finally {
			this.busy = false;
			button.disabled = this.applying;
		}
	}
});
