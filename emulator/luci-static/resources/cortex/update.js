/* Modified 2026-12-31 for the unofficial Archer C6 Cortex development port; see /usr/share/c6-cortex/NOTICE. */
'use strict';
'require baseclass';
return baseclass.extend({status:()=>Promise.resolve(null),rawStatus:()=>Promise.resolve(null),popup:()=>Promise.resolve(),useStyles:()=>Promise.resolve()});
