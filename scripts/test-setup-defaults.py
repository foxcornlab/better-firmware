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
    print(values[args[0]])
elif op == 'set':
    k, v = args[0].split('=', 1)
    values[k] = v
elif op == 'batch':
    for line in sys.stdin:
        if line.startswith('set '):
            k, v = line[4:].strip().split('=', 1)
            values[k] = v.strip("'")
state.write_text(json.dumps(values))
'''
BASE = {'system.@system[0].hostname': 'OpenWrt', 'network.lan.ipaddr': '192.168.1.1',
        'network.wan.proto': 'dhcp'}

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
    for changed, password, expected in [
        ({}, '', '0'),
        ({'network.lan.ipaddr': '192.168.1.1/24'}, '', '0'),
        ({}, '$test-hash', '1'),
        ({'network.wan.proto': 'pppoe'}, '', '1'),
        ({'system.@system[0].hostname': 'AlreadyConfigured'}, '', '1'),
        ({'cortex.setup': 'setup', 'cortex.setup.done': '0'}, '$test-hash', '0'),
        ({'cortex.setup': 'setup', 'cortex.setup.done': '1'}, '', '1'),
    ]:
        state.write_text(json.dumps(BASE | changed))
        (root / 'etc/shadow').write_text('root:' + password + ':0:0:99999:7:::\n')
        subprocess.run(['/bin/sh', str(script)], check=True, env=env)
        result = json.loads(state.read_text())
        assert result['cortex.setup.done'] == expected, changed
        assert result['network.wan.proto'] == (BASE | changed)['network.wan.proto']
        if 'system.@system[0].hostname' in changed:
            assert result['system.@system[0].hostname'] == changed['system.@system[0].hostname']
print('First-boot defaults: seven fresh, in-progress and existing-install fixtures passed.')
