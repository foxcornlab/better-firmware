'use strict';
import {popen} from 'fs';
const helper='/usr/libexec/better-firmware-ota';
function status() {
 const p=popen(helper+' status','r');
 let raw=''; if(p){raw=p.read('all');p.close();}
 try {return json(raw);}catch(e){return {can_install:false,update:{state:'error',message:'The OTA helper is not available.'}};}
}
function queue(action, digest) {
 // Only fixed actions and a strictly validated digest can enter the shell command.
 const cmd=helper+' '+action+(digest?' '+digest:'');
 const p=popen('('+cmd+' </dev/null >/dev/null 2>&1 &)','r');
 if(!p)return {accepted:false};
 p.close();return {accepted:true};
}
return {'c6.updates':{
 check:{call:status},
 stage:{call:function(){return queue('stage');}},
 cancel:{call:function(){return queue('cancel');}},
 install:{args:{sha256:''},call:function(req){
   const digest=req.args?.sha256;
   if(type(digest)!='string'||!match(digest,/^[a-f0-9]{64}$/))return {accepted:false};
   return queue('install', digest);
 }}
}};
