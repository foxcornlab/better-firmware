"use strict";
document.addEventListener("DOMContentLoaded", () => {
  const file = [...document.scripts].find((s)=>s.src && new URL(s.src).pathname.endsWith("/lab.js"));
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
  const explain = document.createElement("span");
  explain.className="bf-lab-feedback"; explain.setAttribute("role","status");
  explain.hidden=true;
  if (new URLSearchParams(location.search).has("previewUnavailable")) {
    explain.textContent="That screen isn't part of the browser demo. Choose an available screen below.";
    explain.hidden=false;
  }
  function navigate(url) {
    if (document.querySelector('#u-toast[data-kind="busy"]')) {
      explain.textContent="Settings are being saved. Wait for Apply to finish, then try again.";
      explain.hidden=false;
      return false;
    }
    if (url.pathname !== location.pathname || url.search !== location.search)
      document.documentElement.dataset.bfNavigating="1";
    location.assign(url.href);
    return true;
  }
  select.addEventListener("change",()=>{
    if (!navigate(new URL("cgi-bin/luci/admin/"+select.value,root)))
      select.value=here || "dashboard";
  });
  document.addEventListener("click", event => {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || !(event.target instanceof Element)) return;
    const link=event.target.closest("a[href]");
    if (!link) return;
    const url=new URL(link.href, root), admin=new URL("cgi-bin/luci/admin/",root);
    if (url.origin !== root.origin) return;
    if (url.pathname === admin.pathname.replace(/\/$/,"")) {
      event.preventDefault(); event.stopImmediatePropagation();
      navigate(new URL("cgi-bin/luci/admin/dashboard",root));
      return;
    }
    if (!url.pathname.startsWith(admin.pathname)) return;
    const screen=url.pathname.slice(admin.pathname.length).replace(/\/$/,"");
    if (screen === "settings/system") {
      event.preventDefault(); event.stopImmediatePropagation();
      navigate(new URL("cgi-bin/luci/admin/settings/management"+url.hash,root));
      return;
    }
    event.preventDefault(); event.stopImmediatePropagation();
    if (!screen || Object.hasOwn(pages,screen)) {
      navigate(url);
      return;
    }
    const label=link.getAttribute("aria-label") || link.getAttribute("title") || link.textContent.trim() || "This screen";
    explain.textContent=label+" isn't part of the browser demo. Choose another screen below.";
    explain.hidden=false;
  },true);
  const reset=document.createElement("button");reset.type="button";reset.textContent="Reset sample settings";
  reset.addEventListener("click",async()=>{
    if(!window.confirm("Reset all sample settings saved by this browser?"))return;
    const r=await fetch(new URL("reset",root),{method:"POST"});
    if(r.ok)location.reload();else msg.textContent="Reset failed; try reloading the emulator.";
  });
  const exit=document.createElement("a");exit.href=new URL("../",root);exit.textContent="Gallery";
  notice.append(explain,msg,select,reset,exit);document.body.append(notice);
  new ResizeObserver(()=>document.documentElement.style.setProperty("--bf-lab-height",notice.offsetHeight+"px")).observe(notice);
});
