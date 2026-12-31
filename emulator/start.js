"use strict";
(async () => {
  const status = document.getElementById("status");
  try {
    if (!navigator.serviceWorker) throw Error("This browser does not support the emulator.");
    await navigator.serviceWorker.register("./sw.js");
    await navigator.serviceWorker.ready;
    if (!navigator.serviceWorker.controller) {
      await new Promise((resolve,reject) => {
        const timer=setTimeout(()=>reject(Error("Emulator startup timed out. Reload this page to retry.")),12000);
        navigator.serviceWorker.addEventListener("controllerchange",()=>{clearTimeout(timer);resolve();},{once:true});
        if(navigator.serviceWorker.controller){clearTimeout(timer);resolve();}
      });
    }
    location.replace("./cgi-bin/luci/admin/dashboard");
  } catch (error) { status.textContent=error.message; }
})();
