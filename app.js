"use strict";
const $ = (selector) => document.querySelector(selector);
const names = {dashboard:"Dashboard", wifi:"Wi-Fi", internet:"Internet", cybersecure:"Ad blocking", mesh:"Mesh", updates:"Updates"};
const read = (key) => { try { return localStorage.getItem(key); } catch { return null; } };
const save = (key, value) => { try { localStorage.setItem(key, value); return true; } catch { return false; } };
const initial = location.hash.slice(1);
let screen = Object.hasOwn(names, initial) ? initial : "dashboard";
let theme = read("bf-theme") === "dark" ? "dark" : "light";
function render() {
  document.documentElement.dataset.theme = theme;
  $("#theme").setAttribute("aria-pressed", String(theme === "dark"));
  $("#theme").textContent = theme === "light" ? "Dark mode" : "Light mode";
  const desktop = "./assets/" + screen + "-" + theme + "-desktop.png";
  const phone = ["dashboard","wifi"].includes(screen) ? "./assets/" + screen + "-" + theme + "-phone.png" : null;
  if (phone) $("#phone").setAttribute("srcset",phone); else $("#phone").removeAttribute("srcset");
  $("#capture").src = desktop;
  $("#capture").alt = "Better Firmware " + names[screen] + " screen in " + theme + " mode with example data";
  $("#zoom").href = desktop;
  $("#zoom").setAttribute("aria-label","Open the full " + names[screen] + " screenshot");
  $("#screen-title").textContent = names[screen];
  document.querySelectorAll("[data-page]").forEach((btn) => btn.setAttribute("aria-pressed",String(btn.dataset.page === screen)));
}
$("#screens").addEventListener("click",(event) => {
  const button = event.target.closest("button[data-page]");
  if (!button) return;
  screen = button.dataset.page; history.replaceState(null,"","#"+screen); render();
});
$("#theme").addEventListener("click",() => {
  theme = theme === "light" ? "dark" : "light"; save("bf-theme",theme); render();
});
const defaultName = "Better Firmware Lab";
$("#ssid").value = read("bf-ssid") || defaultName;
$("#sample").addEventListener("submit",(event) => {
  event.preventDefault();
  const name = $("#ssid").value.trim();
  if (!name) { $("#status").textContent = "Enter an example network name."; return; }
  $("#status").textContent = save("bf-ssid",name)
    ? "Sample saved in this browser." : "Browser storage is unavailable. Nothing was saved.";
});
$("#reset").addEventListener("click",() => {
  try { localStorage.removeItem("bf-ssid"); } catch {}
  $("#ssid").value = defaultName;
  $("#status").textContent = "Example network name restored.";
});
render();
