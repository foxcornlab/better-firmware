#!/usr/bin/env python3
"""Run applicable upstream mapper tests against the generated overlay."""
from pathlib import Path
import shutil,subprocess,json
ROOT=Path(__file__).resolve().parents[1]
testroot=ROOT/'artifacts/test-source'
if testroot.exists():shutil.rmtree(testroot)
testroot.mkdir(parents=True)
shutil.copytree(ROOT/'upstream/luci-cortex/packages/luci-app-cortex/tests',testroot/'tests')
(testroot/'htdocs').symlink_to('../../overlay/www',target_is_directory=True)
(testroot/'root').symlink_to('../../overlay',target_is_directory=True)
results=[]
for suite in ['wan','vlan']:
    p=subprocess.run(['node',str(testroot/'tests'/suite/'run.js')],capture_output=True,text=True)
    log=p.stdout+p.stderr
    (ROOT/'reports'/('unit-'+suite+'.log')).write_text(log)
    results.append({'suite':suite,'exit':p.returncode,'last_lines':log.splitlines()[-3:]})
(ROOT/'reports/unit-tests.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results,indent=2))
raise SystemExit(int(any(r['exit'] for r in results)))
