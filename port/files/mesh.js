'use strict';
'require view';
'require uci';
'require rpc';
'require cortex.set as set';

const status = rpc.declare({ object: 'c6.mesh', method: 'status' });

return view.extend({
	load: () => Promise.all([set.useStyles(), uci.load('wireless'), L.resolveDefault(status(), {})]),
	render([,, caps]) {
		const radios = uci.sections('wireless', 'wifi-device');
		const s = uci.get('wireless', 'c6_mesh') || {};
		const form = new set.Form();
		const enabled = v => !!v.enabled;
		const radio = s.device || radios[0]?.['.name'];

		form.check('enabled', _('Enable mesh backhaul'), s.disabled === '0', _('Connect compatible OpenWrt nodes using 802.11s'));
		form.select('device', _('Radio'), radio,
			radios.map(r => [r['.name'], r.band === '5g' ? '5 GHz' : '2.4 GHz']), { show: enabled });
		form.input('id', _('Mesh ID'), s.mesh_id || 'cortex-mesh', {
			show: enabled, validate: v => set.vSSID(v) ? _('Use a mesh ID of 1–32 bytes.') : null
		});
		form.input('key', _('Mesh password'), s.key || '', {
			password: true, trim: false, show: enabled,
			validate: v => /^[\x20-\x7e]{8,63}$/.test(v) ? null : _('Use 8–63 printable characters.')
		});
		form.input('channel', _('Fixed channel'), uci.get('wireless', radio, 'channel') || '', {
			show: enabled,
			validate: (v, options) => {
				const five = uci.get('wireless', options.device, 'band') === '5g';
				const n = Number(v);
				return /^\d+$/.test(v) && (five ? n >= 32 && n <= 196 : n >= 1 && n <= 14)
					? null : _('Enter a fixed channel supported by the selected band.');
			}
		});
		form.text('', _('Use the same mesh ID, password, band and fixed channel on every peer. Channel changes also affect the access points on that radio.'), { show: enabled });

		return E('div', {'class': 'u-set c6-mesh-page'}, [
			set.box(_('OpenWrt Mesh'), 'network', [
				set.info(_('Experimental 802.11s backhaul. This does not join TP-Link OneMesh, EasyMesh or Deco.')),
				E('p', {'class': 'u-muted'}, [caps.simulated
					? _('Simulator: no radio or peer is connected.')
					: caps.supported ? _('The driver reports mesh support. Test the selected radio and peers before deployment.')
					: _('Mesh can’t be enabled until the driver reports support.')]),
				set.editor({ flat: true, form, save: v => {
					if (!v.enabled) {
						if (uci.get('wireless', 'c6_mesh'))
							set.put('wireless', 'c6_mesh', 'disabled', '1');
						return;
					}
					if (!caps.supported || !radios.some(r => r['.name'] === v.device))
						throw new Error(_('Mesh support has not been confirmed for this router.'));
					if (!uci.get('wireless', 'c6_mesh'))
						uci.add('wireless', 'wifi-iface', 'c6_mesh');
					for (const [k, value] of Object.entries({
						device: v.device, mode: 'mesh', network: 'lan', mesh_id: v.id, encryption: 'sae',
						key: v.key, mesh_fwding: '1', disabled: '0'
					})) set.put('wireless', 'c6_mesh', k, value);
					set.put('wireless', v.device, 'channel', v.channel);
				}}),
				E('details', {'class': 'c6-mesh-notes'}, [
					E('summary', {}, [ _('Wiring and DHCP notes') ]),
					E('p', {'class': 'u-muted'}, [
						_('This backhaul joins LAN. Keep one DHCP server for this LAN and disable DHCP on satellite bridges. Avoid a second Ethernet path unless you configure loop prevention.')
					])
				])
			])
		]);
	},
	handleSave: null,
	handleSaveApply: null,
	handleReset: null
});
