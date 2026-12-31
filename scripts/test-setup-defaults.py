#!/usr/bin/env python3
"""Run the packaged first-boot defaults against disposable UCI fixtures."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DEFAULTS = ROOT / 'overlay/etc/uci-defaults/90-c6-cortex'
FAKE_UCI = '''#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
state = Path(os.environ['FIXTURE'])
values = json.loads(state.read_text())
op, *args = sys.argv[2:]
if op == 'get':
    if args[0] not in values: sys.exit(1)
    item = values[args[0]]
    print(' '.join(item) if isinstance(item, list) else item)
elif op in ('set', 'add_list'):
    k, v = args[0].split('=', 1)
    if op == 'set':
        values[k] = v
    else:
        values.setdefault(k, []).append(v)
elif op == 'batch':
    for line in sys.stdin:
        if line.startswith(('set ', 'add_list ')):
            command, expr = line.strip().split(' ', 1)
            k, v = expr.split('=', 1)
            if command == 'set':
                values[k] = v.strip("'")
            else:
                values.setdefault(k, []).append(v.strip("'"))
state.write_text(json.dumps(values))
'''
NTP = [f'{i}.openwrt.pool.ntp.org' for i in range(4)]
BASE = {'system.ntp.server': NTP, 'system.ntp.enabled': '1','system.@system[0].hostname': 'OpenWrt', 'network.lan.ipaddr': '192.168.1.1',
        'network.wan.proto': 'dhcp', 'dhcp.@dnsmasq[0]': 'dnsmasq'}

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / 'etc/config').mkdir(parents=True)
    (root / 'bin').mkdir()
    (root / 'bin/uci').write_text(FAKE_UCI)
    (root / 'bin/uci').chmod(0o755)
    script = root / 'defaults'
    content = DEFAULTS.read_text()
    # All hardware-specific paths point into the fixture; no services start.
    script.write_text(content.replace('/etc/', str(root / 'etc') + '/').split('# Ad blocking')[0] + '\n')
    state = root / 'state.json'
    env = dict(os.environ, FIXTURE=str(state), PATH=str(root / 'bin') + os.pathsep + os.environ['PATH'])
    for changed, password, expected, expected_dns in [
        ({}, '', '0', ['1.1.1.1', '8.8.8.8']),
        ({'network.lan.ipaddr': '192.168.1.1/24'}, '', '0', ['1.1.1.1', '8.8.8.8']),
        ({}, '$test-hash', '1', None),
        ({'network.wan.proto': 'pppoe'}, '', '1', None),
        ({'system.@system[0].hostname': 'AlreadyConfigured'}, '', '1', None),
        ({'cortex.setup': 'setup', 'cortex.setup.done': '0'}, '$test-hash', '0', None),
        ({'cortex.setup': 'setup', 'cortex.setup.done': '1'}, '', '1', None),
        ({'dhcp.@dnsmasq[0].server': '192.0.2.10'}, '', '0', '192.0.2.10'),
        ({'dhcp.@dnsmasq[1]': 'dnsmasq'}, '', '0', None),
        ({'system.ntp.server': ['lab.example.invalid'], 'system.ntp.enabled': '0'}, '', '0', ['1.1.1.1', '8.8.8.8']),
        ({'network.wan.dns': '192.0.2.10', 'network.wan.peerdns': '0'}, '', '0', None),
        ({'cortex.setup': 'setup', 'cortex.setup.done': '1', 'dhcp.@dnsmasq[0].server': '94.140.14.14'},
         '$test-hash', '1', '94.140.14.14'),
    ]:
        state.write_text(json.dumps(BASE | changed))
        (root / 'etc/shadow').write_text('root:' + password + ':0:0:99999:7:::\n')
        subprocess.run(['/bin/sh', str(script)], check=True, env=env)
        result = json.loads(state.read_text())
        assert result['cortex.setup.done'] == expected, changed
        assert result.get('dhcp.@dnsmasq[0].server') == expected_dns, changed
        if isinstance(expected_dns, list):
            assert result['dhcp.@dnsmasq[0].noresolv'] == result['dhcp.@dnsmasq[0].strictorder'] == '1'
        expected_ntp = changed.get('system.ntp.server', NTP)
        is_fresh = not password and not any(k in changed for k in ('network.wan.proto','system.@system[0].hostname','cortex.setup.done'))
        if is_fresh and expected_ntp == NTP:
            expected_ntp = NTP + ['time.cloudflare.com']
        assert result['system.ntp.server'] == expected_ntp, changed
        assert result['system.ntp.enabled'] == changed.get('system.ntp.enabled', '1')
        assert result['network.wan.proto'] == (BASE | changed)['network.wan.proto']
        if 'system.@system[0].hostname' in changed:
            assert result['system.@system[0].hostname'] == changed['system.@system[0].hostname']
print('First-boot defaults: twelve fresh and existing-install DNS and NTP fixtures passed.')
