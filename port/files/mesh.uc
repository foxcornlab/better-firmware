'use strict';
import {popen} from 'fs';
return {'c6.mesh':{status:{call:function(){
 const p=popen('/usr/sbin/iw phy 2>/dev/null','r');
 const text=p?p.read('all'):'';
 if(p)p.close();
 return {supported:index(text??'','mesh point')>=0,simulated:false};
}}}};
