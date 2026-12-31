'use strict';
import {popen,readfile,writefile,stat} from 'fs';
const cache='/tmp/c6-release-check.json';
return {'c6.updates':{check:{call:function(){
 if(stat(cache)?.mtime>time()-300){try{return json(readfile(cache));}catch(e){}}
 const p=popen('/usr/bin/curl --fail --silent --show-error --connect-timeout 5 --max-time 15 --proto =https https://api.github.com/repos/foxcornlab/archer-c6-cortex/releases/latest 2>/dev/null','r');
 const raw=p?p.read('all'):'';if(p)p.close();
 let r;try{r=json(raw);}catch(e){r=null;}
 const result=r?.tag_name?{state:'available',version:r.tag_name,message:'A GitHub release is available for review. Installation remains disabled.',url:r.html_url}:{state:'no-release',message:'No published stable release was found, or GitHub is temporarily unavailable. Installation remains disabled.'};
 writefile(cache,sprintf('%J',result));return result;
}}}};
