'use strict';
'require view';
'require rpc';
'require uci';
'require ui';
'require dom';
'require cortex.set as set';

const status = rpc.declare({ object: 'cortex.setup', method: 'status', expect: { '': {} } });
const stampKey = 'c6.setup.pending';
const steps = [ _('Administrator'), _('Internet'), _('Wi-Fi'), _('Review') ];
const protocolNames = { keep: _('Keep current settings'), dhcp: _('Automatic IP (DHCP)'), pppoe: _('PPPoE') };

return view.extend({
	handleSave: null,
	handleSaveApply: null,
	handleReset: null,

	async load() {
		const [st, , countries] = await Promise.all([
			status(), uci.load(['cortex', 'network', 'wireless']), set.countries(), set.useStyles()
		]);
		this.countryChoices = set.countryChoices(countries);
		return st;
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
		this.idx = this.adminSet ? 1 : 0;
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
		if (this.idx == 0) {
			f.input('admin', _('New administrator password'), '', { password: true, trim: false, validate: set.vAdminPw });
			f.input('again', _('Confirm administrator password'), '', { password: true, trim: false, validate: (v, a) =>
				v == a.admin ? null : _('The passwords do not match.') });
		}
		if (this.idx == 1) {
			const ppp = v => v.proto == 'pppoe';
			const canClone = v => this.wan?.device == 'wan' && v.proto != 'keep';
			const choices = this.wan?.['.type'] == 'interface' && this.wan.device ?
				Object.entries(protocolNames) : [ ['keep', protocolNames.keep] ];
			f.select('proto', _('Internet connection type'), 'keep', choices);
			f.input('username', _('PPPoE username'), '', { show: ppp,
				validate: v => v.trim() && !/[\x00-\x1f\x7f]/.test(v) ? null : _('Enter the username from your provider.') });
			f.input('password', _('PPPoE password'), '', { password: true, trim: false, show: ppp,
				validate: v => v && !/[\x00-\x1f\x7f]/.test(v) ? null : _('Enter the password from your provider.') });
			f.input('mac', _('WAN MAC address (optional)'), '', {
				show: canClone, placeholder: '02:00:00:00:00:01',
				validate: v => !v || (/^(?:[\da-f]{2}:){5}[\da-f]{2}$/i.test(v) &&
					!(parseInt(v.slice(0, 2), 16) & 1) && v != '00:00:00:00:00:00')
					? null : _('Enter a valid unicast MAC address, or leave it blank.')
			});
		}
		if (this.idx == 2) {
			f.check('enable', _('Set up Wi-Fi now'), false);
			const enabled = v => v.enable;
			f.select('country', _('Country or region'), '', [ ['', _('Select your location')], ...this.countryChoices ], { show: enabled,
				validate: v => this.countryChoices.some(row => row[0] == v) ? null : _('Select where this router is used.') });
			f.input('ssid', _('Wi-Fi name'), '', { show: enabled, validate: set.vSSID });
			f.input('key', _('Wi-Fi password'), '', { show: enabled, password: true, trim: false, validate: v =>
				/^[\x20-\x7e]{8,63}$/.test(v) ? null : _('Use 8–63 printable characters for the Wi-Fi password.') });
		}
		return (this.forms[this.idx] = f);
	},

	draw() {
		const titles = [ _('Secure your router'), _('Connect to your provider'), _('Create your Wi-Fi network'), _('Review and finish') ];
		const help = [ _('Set the password for this router’s admin page. It is separate from your provider and Wi-Fi passwords.'),
			_('Choose PPPoE if your provider gave you a username and password. Enter a WAN MAC address only if your provider requires one. For VLAN tagging or a static IP, keep the current settings here and use Settings → Internet.'),
			_('Use the location where the router operates. You can leave the radio settings as they are and set up Wi-Fi later.'),
			_('Keep the Ethernet cable connected. Settings are rolled back if this browser can’t reconnect to the router to confirm them.') ];
		const i = this.idx, f = this.ready || i == 3 ? null : this.form();
		if (f) f.refresh();
		const wan = this.forms[1]?.values().proto ?? 'keep', wifi = this.forms[2]?.values();
		const msg = E('p', { 'role': 'status', 'class': 'u-muted' }, [ this.notice || '' ]);
		const action = E('button', { 'class': 'btn cbi-button-positive important', 'type': 'button',
			'click': () => this.next(action, msg) }, [ i == 3 ? _('Apply and finish') : i == 0 ? _('Set password and continue') : _('Continue') ]);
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
						E('i', { 'style': `width:${this.ready ? 100 : (i + 1) * 25}%` })
					])
				]),
				E('div', { 'class': 'u-wiz-head' }, [ E('h2', { 'id': 'u-wiz-title', 'tabindex': '-1' }, [ this.ready ? _('Setup saved') : titles[i] ]) ]),
				E('div', { 'class': 'u-wiz-body' }, this.ready ? [
					E('p', {}, [ _('Setup is saved. Check WAN status on the dashboard; a saved configuration does not confirm that your provider has connected.') ]),
					E('a', { 'class': 'btn cbi-button-positive', 'href': L.url('admin/dashboard') }, [ _('Open dashboard') ])
				] : [
					E('p', { 'class': 'u-muted' }, [ help[i] ]),
					i == 2 && (!this.aps.length || !this.countryChoices.length)
						? E('p', {}, [ _('Wi-Fi setup is unavailable here. Use the Wi-Fi settings after setup.') ]) : f?.node ?? '',
					i == 3 ? E('ul', {}, [
						E('li', {}, [ _('Administrator password is set.') ]),
						E('li', {}, [ _('Internet: %s').format(protocolNames[wan]) ]),
						wan != 'keep' && this.forms[1]?.values().mac ? E('li', {}, [ _('WAN MAC override entered.') ]) : '',
						E('li', {}, [ wifi?.enable ? _('Wi-Fi: %s (%s)').format(wifi.ssid, wifi.country) : _('Wi-Fi settings unchanged.') ])
					]) : '',
					msg,
					E('div', { 'class': 'button-row' }, [
						i > 1 ? E('button', { 'type': 'button', 'class': 'btn', 'click': () => {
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
			if (this.idx < 3) {
				this.idx++;
				this.notice = '';
				this.draw();
				return;
			}
			if (!this.adminSet)
				throw new Error(_('Set the administrator password before finishing.'));
			const wan = this.forms[1].values(), wifi = this.forms[2].values();
			const pending = await uci.changes();
			if (Object.values(pending ?? {}).some(changes => changes.length))
				throw new Error(_('Apply or discard other pending changes before finishing setup, then reload this page.'));
			if (wan.proto != 'keep') {
				uci.set('network', 'wan', 'proto', wan.proto);
				if (wan.proto == 'pppoe') {
					uci.set('network', 'wan', 'username', wan.username.trim());
					uci.set('network', 'wan', 'password', wan.password);
					uci.set('network', 'wan', 'ipv6', 'auto');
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
			if (wifi.enable && this.aps.length && this.countryChoices.length) {
				for (const ap of this.aps) {
					uci.set('wireless', ap.device, 'country', wifi.country);
					uci.set('wireless', ap.device, 'disabled', '0');
					for (const [k, v] of Object.entries({ ssid: wifi.ssid, encryption: 'psk2', key: wifi.key, disabled: '0' }))
						uci.set('wireless', ap['.name'], k, v);
				}
			}
			if (!uci.get('cortex', 'setup')) uci.add('cortex', 'setup', 'setup');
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
