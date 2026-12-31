"use strict";
document.addEventListener("DOMContentLoaded", () => {
  const file = [...document.scripts].find((s)=>s.src.endsWith("/lab.js"));
  const root = new URL(".",file.src);
  const pages = {
    dashboard:"Dashboard", clients:"Clients", topology:"Topology", ports:"Ports",
    "settings/overview":"Settings", "settings/internet":"Internet", "settings/wifi":"Wi-Fi",
    "settings/networks":"Networks", "settings/cybersecure":"Ad blocking", "settings/mesh":"Mesh",
    "settings/updates":"Updates", "settings/management":"Management", "settings/policy/zones":"Firewall zones"
  };
  const notice = document.createElement("aside");
  notice.className="bf-lab";
  const msg=document.createElement("span");msg.textContent="Browser emulator · Sample data only · No router connected";
  const select=document.createElement("select");
  select.setAttribute("aria-label","Emulator screens");
  const here=location.pathname.split("/admin/")[1]?.replace(/\/$/,"");
  for(const [page,label] of Object.entries(pages)){
    const item=document.createElement("option");item.value=page;item.textContent=label;item.selected=page===here;select.append(item);
  }
  select.addEventListener("change",()=>location.href=new URL("cgi-bin/luci/admin/"+select.value,root));
  const reset=document.createElement("button");reset.type="button";reset.textContent="Reset sample settings";
  reset.addEventListener("click",async()=>{
    if(!window.confirm("Reset all sample settings saved by this browser?"))return;
    const r=await fetch(new URL("reset",root),{method:"POST"});
    if(r.ok)location.reload();else msg.textContent="Reset failed; try reloading the emulator.";
  });
  const exit=document.createElement("a");exit.href=new URL("../",root);exit.textContent="Gallery";
  notice.append(msg,select,reset,exit);document.body.append(notice);
  new ResizeObserver(()=>document.documentElement.style.setProperty("--bf-lab-height",notice.offsetHeight+"px")).observe(notice);
});
