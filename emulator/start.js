"use strict";
(async () => {
  const status = document.getElementById("status");
  const fallback = document.getElementById("startup-help");
  const screens = new Set(["dashboard","clients","topology","ports","settings/overview",
    "settings/internet","settings/wifi","settings/networks","settings/cybersecure",
    "settings/mesh","settings/updates","settings/management","settings/policy/zones"]);
  const query = new URLSearchParams(location.search);
  if (query.has("screenError")) {
    status.textContent = "That simulator screen could not load.";
    fallback.hidden = false;
    return;
  }
  let timer, expired = false;
  try {
    if (!navigator.serviceWorker) throw Error("This browser blocks the local simulator.");
    const timeout = new Promise((_, reject) => {
      timer = setTimeout(() => { expired = true; reject(Error("The simulator took too long to start.")); }, 12000);
    });
    await Promise.race([(async () => {
      await navigator.serviceWorker.register("./sw.js", {updateViaCache:"none"});
      if (!navigator.serviceWorker.controller) {
        await new Promise(resolve => {
          const ready = () => {
            if (!navigator.serviceWorker.controller) return;
            navigator.serviceWorker.removeEventListener("controllerchange", ready);
            resolve();
          };
          navigator.serviceWorker.addEventListener("controllerchange", ready);
          ready();
        });
      }
      // A cached worker may control the launcher until the new one activates.
      while (!expired) {
        const ready = await fetch("./health", {cache:"no-store"});
        const state = ready.ok ? await ready.json().catch(()=>null) : null;
        if (state?.ready) return;
        if (ready.status === 503) throw Error("Local simulator data is not available in this browser.");
        await new Promise(resolve => setTimeout(resolve, 300));
      }
    })(), timeout]);
    const requested = query.get("screen");
    const unavailable = query.has("unavailable") || requested && !screens.has(requested);
    location.replace("./cgi-bin/luci/admin/" + (screens.has(requested) ? requested : "dashboard")
      + (unavailable ? "?previewUnavailable=1" : ""));
  } catch (error) {
    status.textContent = error.message;
    fallback.hidden = false;
  } finally { clearTimeout(timer); }
})();
