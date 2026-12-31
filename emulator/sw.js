"use strict";
const root = new URL(self.registration.scope);
const safeKey = /^[a-zA-Z0-9_.@:\[\]-]{1,128}$/;
const writable = new Set(["wireless","network","firewall","dhcp","adblock-fast","cortex"]);
const clone = typeof structuredClone === "function"
  ? structuredClone : (value) => value === undefined ? undefined : JSON.parse(JSON.stringify(value));
const canonical = (o) => Array.isArray(o) ? "[" + o.map(canonical).join(",") + "]"
  : o && typeof o === "object" ? "{" + Object.keys(o).sort().map(k=>JSON.stringify(k)+":"+canonical(o[k])).join(",") + "}"
  : JSON.stringify(o);
let fixtures;
function environment() {
  return fixtures ??= Promise.all(["data/fixtures.json","data/defaults.json"].map(path =>
    fetch(new URL(path, root), {cache:"no-store"}).then(r => {
      if (!r.ok) throw Error("Missing emulator data: " + path);
      return r.json().then(value => {
        if (!value || typeof value !== "object" ||
            (path.endsWith("fixtures.json") && !Array.isArray(value.pages)))
          throw Error("Invalid emulator data: " + path);
        return value;
      });
    })
  )).catch(error => { fixtures = undefined; throw error; });
}
let db;
function openDb() {
  return db ??= new Promise((resolve,reject)=>{
    const req=indexedDB.open("better-firmware-emulator:"+root.pathname,1);
    req.onupgradeneeded=()=>req.result.createObjectStore("settings");
    req.onsuccess=()=>resolve(req.result);
    req.onerror=()=>reject(req.error);
  });
}
function storage(mode,action){
  return openDb().then(d=>new Promise((res,rej)=>{
    const tx=d.transaction("settings",mode);const req=action(tx.objectStore("settings"));
    tx.oncomplete=()=>res(req.result);tx.onerror=()=>rej(tx.error);tx.onabort=()=>rej(tx.error);
  }));
}
const fresh=(defaults)=>({applied:clone(defaults),values:clone(defaults),changes:{}});
let tail=Promise.resolve();
function serial(fn){
  const p=tail.then(fn,fn);tail=p.catch(()=>{});return p;
}
const reply=(result,status=200)=>new Response(JSON.stringify(result),{status,headers:{"content-type":"application/json","cache-control":"no-store"}});
const valid=(k)=>typeof k==="string"&&safeKey.test(k)&&!["__proto__","constructor","prototype"].includes(k);
function uci(state, method, p){
  const c=p.config, id=p.section, opt=p.option;
  if(method==="configs")return{configs:Object.keys(state.values)};
  if(method==="changes")return{changes:clone(state.changes)};
  if(method==="confirm")return{};
  if(method==="apply"){state.applied=clone(state.values);state.changes={};return{};}
  if(!valid(c)||!Object.hasOwn(state.values,c))throw Error("Unknown configuration");
  const items=state.values[c];
  if(method==="get"){
    if(id){
      if(!valid(id)||!Object.hasOwn(items,id))throw Error("Unknown section");
      if(opt){if(!valid(opt)||!Object.hasOwn(items[id],opt))throw Error("Unknown option");return{value:clone(items[id][opt])};}
      return {values:clone(items[id])};
    }
    return {values:Object.fromEntries(Object.entries(items).filter(([,v])=>!p.type||v[".type"]===p.type))};
  }
  if(!writable.has(c))throw Error("Configuration is read-only");
  const changes=state.changes[c]??=[];
  if(method==="add"){
    const section=p.name||"cfg"+crypto.randomUUID().slice(0,8);
    if(!valid(section)||!valid(p.type)||Object.hasOwn(items,section))throw Error("Invalid section");
    const values=options(p.values);if(Object.keys(items).length>=150)throw Error("Section limit");
    items[section]={".type":p.type,".name":section,".index":Object.keys(items).length,".anonymous":!p.name,...values};changes.push(["add",section,p.type]);return{section};
  }
  if(method==="order"){
    if(!Array.isArray(p.sections)||!p.sections.every(s=>valid(s)&&Object.hasOwn(items,s)))throw Error("Invalid order");
    p.sections.forEach((s,i)=>{items[s][".index"]=i;});changes.push(["order",...p.sections]);return{};
  }
  if(method==="revert"){state.values[c]=clone(state.applied[c]||{});delete state.changes[c];return{};}
  if(method==="commit"){state.applied[c]=clone(items);delete state.changes[c];return{};}
  if(!valid(id)||!Object.hasOwn(items,id))throw Error("Unknown section");
  if(method==="set"){
    for(const [k,v] of Object.entries(options(p.values))){items[id][k]=v;changes.push(["set",id,k,v]);}return{};
  }
  if(method==="delete"){
    if(Array.isArray(p.options)){
      for(const k of p.options){if(!valid(k)||k.startsWith("."))throw Error("Invalid option");}
      for(const k of p.options){delete items[id][k];changes.push(["remove",id,k]);}
    }else{delete items[id];changes.push(["remove",id]);}
    return{};
  }
  throw Error("Unsupported method");
}
function options(raw){
  const obj=raw||{};
  if(typeof obj!=="object"||Array.isArray(obj))throw Error("Invalid values");
  for(const [k,v] of Object.entries(obj)){
    if(!valid(k)||k.startsWith(".")||JSON.stringify(v)?.length>2500||!(typeof v==="string"||typeof v==="number"||typeof v==="boolean"||Array.isArray(v)&&v.every(x=>typeof x==="string"||typeof x==="number")))throw Error("Invalid option");
  }
  return obj;
}
const fixture = (f,obj,method,args)=>{
  const entries=f.rpc[obj+"."+method];
  if(!entries)return undefined;
  const match=entries[canonical(args)];
  if(match!==undefined)return match;
  const useFirst = new Set(["cortex.latency.history","cortex.health.status","cortex.live.sample","cortex.live.watch","cortex.isp.status","cortex.clientid.history","cortex.speedtest.history","luci.getFeatures","luci.getTimezones","luci.getInitList","luci.getMountPoints","luci.getLocaltime"]);
  return useFirst.has(obj+"."+method)?Object.values(entries)[0]:undefined;
};
function rpc(call,f,state){
  const id=call?.id, out=(v)=>({jsonrpc:"2.0",id,result:v===undefined?[4]:[0,v]});
  if(call?.method==="list")return{jsonrpc:"2.0",id,result:{}};
  if(call?.method!=="call"||!Array.isArray(call.params))return out();
  const [,obj,method,raw]=call.params,args=raw&&typeof raw==="object"&&!Array.isArray(raw)?raw:{};
  try{
    if(obj==="uci"){
      if(method==="get"&&!Object.hasOwn(state.values,args.config))return out(fixture(f,obj,method,args));
      return out(uci(state,method,args));
    }
    if(obj==="session" && method==="access")return out({access:true});
    if(obj==="session" && method==="get")return out({values:{username:"root"}});
    if(obj==="c6.updates"&&method==="check")return out({simulated:true,state:"no-release",message:"No firmware is downloaded or installed by this emulator."});
    if(obj==="luci.adblock-fast"&&method==="getInitStatus"){
      const cfg=state.applied["adblock-fast"]||{}, enabled=cfg.config?.enabled==="1";
      const active=enabled&&Object.values(cfg).some(x=>x[".type"]==="file_url"&&x.enabled==="1");
      return out({version:"1.2.4",enabled,running:active,status:active?"statusSuccess":"statusStopped",entries:active?42000:0});
    }
    if(obj==="c6.mesh"&&method==="status")return out({supported:true,simulated:true});
    if(obj==="cortex.setup"&&method==="status")return out({done:true});
    return out(fixture(f,obj,method,args));
  }catch{return out();}
}
self.addEventListener("install",()=>self.skipWaiting());
self.addEventListener("activate",(e)=>e.waitUntil(self.clients.claim()));
self.addEventListener("fetch",(e)=>{
  const u=new URL(e.request.url);
  if(u.origin!==root.origin||!u.pathname.startsWith(root.pathname))return;
  const path=u.pathname.slice(root.pathname.length);
  if(e.request.method==="GET"&&(path.startsWith("ubus/subscribe/")||path.includes("/ubus/subscribe/"))){e.respondWith(new Response(null,{status:204}));return;}
  if (e.request.method === "GET" && path === "health") {
    e.respondWith(Promise.all([environment(), storage("readonly", s=>s.get("uci"))])
      .then(()=>reply({ready:true}), ()=>reply({ready:false},503)));
    return;
  }
  if(e.request.method==="GET"&&path.startsWith("cgi-bin/luci")){
    e.respondWith((async()=>{
      const [f]=await environment();
      if(path.endsWith("/admin/menu")){
        const menu=f.extra["/cgi-bin/luci/admin/menu"];
        return menu?new Response(menu[1],{headers:{"content-type":menu[0]}}):reply({});
      }
      const requested=path.split("/admin/")[1]?.replace(/\/$/,"")||"dashboard";
      const selected=requested==="settings/system"?"settings/management":requested;
      if(!f.pages.includes(selected))return Response.redirect(new URL("?screen=dashboard&unavailable=1",root));
      const html=await fetch(new URL("pages/"+selected.replaceAll("/","-")+".html",root),{cache:"no-store"}).then(r=>{if(!r.ok)throw Error("Missing preview screen");return r.text();});
      return new Response(html.replaceAll("__BF_SCOPE__",root.pathname)
        .replaceAll("lab.js\"","lab.js?v=20270101b\"")
        .replaceAll("lab.css\"","lab.css?v=20270101b\""),{headers:{"content-type":"text/html; charset=utf-8","cache-control":"no-store","content-security-policy":"default-src 'self'; connect-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'","referrer-policy":"no-referrer"}});
    })().catch(()=>Response.redirect(new URL("?screenError=1",root))));return;
  }
  if(e.request.method==="GET" && /^luci-static\/resources\/(?:ui\.js|menu-cortex\.js|cortex\/(?:dns\.js|set\.css)|view\/cortex\/(?:dashboard\.js|set\/internet\.js))$/.test(path)){
    e.respondWith(fetch(e.request,{cache:"no-store"})); return;
  }
  if(e.request.method!=="POST")return;
  e.respondWith(serial(async()=>{
    const [f,defaults]=await environment();
    if(path==="reset"){await storage("readwrite",s=>s.delete("uci"));return reply({});}
    const state=await storage("readonly",s=>s.get("uci"))||fresh(defaults);
    if(path.startsWith("ubus")||path.endsWith("/admin/ubus")){
      const raw=await e.request.text(); if(raw.length>50000)return reply({},413);
      let data;try{data=JSON.parse(raw);}catch{return reply({},400);}
      if(Array.isArray(data)&&data.length>100)return reply({},400);
      const mutates=(c)=>c?.params?.[1]==="uci"&&!["get","changes","configs","confirm"].includes(c.params[2]);
      const calls=Array.isArray(data)?data:[data], result=calls.map(c=>rpc(c,f,state));
      if(calls.some(mutates)){
        if(JSON.stringify(state).length>1000000)return reply({},413);
        await storage("readwrite",s=>s.put(state,"uci"));
      }
      return reply(Array.isArray(data)?result:result[0]);
    }
    if(path.includes("/admin/uci/")){
      const op=path.split("/").at(-1);
      if(!["apply_rollback","apply_unchecked","confirm","revert"].includes(op))return reply({},403);
      if(op.startsWith("apply")){state.applied=clone(state.values);state.changes={};}
      if(op==="revert"){state.values=clone(state.applied);state.changes={};}
      await storage("readwrite",s=>s.put(state,"uci"));
      return ["apply_unchecked","confirm"].includes(op)?new Response(null,{status:204}):reply({});
    }
    if(path.startsWith("cgi-bin/cgi-exec")){
      const raw=await e.request.text();
      const command=new URLSearchParams(raw).get("command")||"";
      if(command==="/usr/libexec/luci-peeraddr")return reply({interfaces:[]});
      const replay=f.extra["cgi:"+command];
      return replay?new Response(replay[1],{headers:{"content-type":replay[0]}}):reply({},403);
    }
    return reply({},403);
  }).catch(()=>reply({error:"Browser fixture unavailable"},503)));
});
