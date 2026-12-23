/* Google Analytics 4 — optional analytics, no advertising. */
(function () {
  "use strict";
  const ID = "G-SR5JHNH12G";
  const ENABLED = true;
  const allowedHosts = ["roselamiranda.com", "www.roselamiranda.com"];
  if (!allowedHosts.includes(location.hostname) || !ENABLED) return;
  const storageKey = "rm-analytics-consent-v1";
  const disableKey = "ga-disable-" + ID;
  const lang = true;
  const T = lang ? {
    title: "Estadísticas opcionales", message: "¿Me ayudas a mejorar este sitio? Si aceptas, usaré cookies de Google Analytics para medir visitas y desplazamientos. Tus respuestas del test y mensajes quedan fuera.",
    accept: "Aceptar estadísticas", decline: "Rechazar", settings: "Preferencias de estadísticas"
  } : {
    title: "Optional analytics", message: "With your permission, we use Google Analytics to understand visits and improve this site. You can decline and continue browsing.",
    accept: "Accept analytics", decline: "Decline", settings: "Analytics preferences"
  };
  const path = location.pathname.replace(/index\.html$/, "");
  const safePage = ["/", "/cv/", "/blog/"].includes(path) && !location.search && !location.hash;
  let started = false;
  let paused = false;
  let current = null;
  const read = () => { try { return localStorage.getItem(storageKey); } catch (_) { return current; } };
  function save(value) { current = value; try { localStorage.setItem(storageKey, value); } catch (_) {} }
  window[disableKey] = true;
  function setConsent(value) {
    if (typeof window.gtag === "function") window.gtag("consent", "update", {
      analytics_storage: value, ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied"
    });
  }
  function stop() { window[disableKey] = true; if (started) setConsent("denied"); }
  function cleanReferrer() {
    return "";
  }
  function start() {
    if (!safePage || paused || read() !== "allow") return;
    window[disableKey] = false;
    if (started) { setConsent("granted"); return; }
    started = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
    window.gtag("consent", "default", { analytics_storage: "denied", ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied" });
    setConsent("granted");
    window.gtag("js", new Date());
    const page = { page_location: location.origin + path, page_referrer: cleanReferrer(), page_title: "Rosela Miranda | Sitio profesional" };
    window.gtag("config", ID, { ...page, send_page_view: true, allow_google_signals: false, allow_ad_personalization_signals: false });
    // The Google tag sends the initial view. Do not send a second manual event.
    const tag = document.createElement("script");
    tag.async = true;
    tag.referrerPolicy = "no-referrer";
    tag.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(ID);
    document.head.appendChild(tag);
  }
  // Pause all measurement before any consultation or test interaction.
  function pause() { paused = true; stop(); document.getElementById("site-analytics-choice")?.remove(); }
  document.addEventListener("click", function (event) {
    if (event.target instanceof Element && event.target.closest("[data-article], [data-open-quiz], [data-open-contact], [data-contact-form], a[href*='start/'], a[href*='test=open'], a[href*='#contacto']")) pause();
  }, true);
  document.addEventListener("submit", pause, true);
  document.addEventListener("focusin", function (event) {
    if (event.target instanceof Element && event.target.closest("form, input, textarea, select")) pause();
  }, true);
  window.addEventListener("storage", e=>{if(e.key===storageKey && e.newValue!=="allow")pause();});
  function ui() {
    const existing = document.getElementById("site-analytics-choice");
    if (existing) { existing.remove(); return; }
    const box = document.createElement("section");
    box.id = "site-analytics-choice"; box.setAttribute("role", "region"); box.setAttribute("aria-label", T.title);
    Object.assign(box.style, {position:"fixed",bottom:"16px",left:"16px",right:"16px",maxWidth:"440px",zIndex:"9000",background:"#faf9f5",color:"#34473d",border:"1px solid #d8d8d8",boxShadow:"0 4px 20px #0002",borderRadius:"8px",padding:"16px",font:"14px/1.45 system-ui,sans-serif",textAlign:"left"});
    const title = document.createElement("strong"); title.textContent = T.title; box.append(title);
    const message = document.createElement("p"); message.textContent = T.message; message.style.margin="8px 0 12px"; box.append(message);
    const details=document.createElement("a");
    details.href="/privacidad/"; details.textContent="Ver privacidad"; details.style.cssText="display:inline-block;margin-bottom:10px;text-decoration:underline;color:inherit";box.append(details);
    const buttons = document.createElement("div"); Object.assign(buttons.style,{display:"flex",gap:"8px",flexWrap:"wrap"}); box.append(buttons);
    for (const [value,label] of [["deny",T.decline],["allow",T.accept]]) {
      const button = document.createElement("button"); button.type = "button"; button.textContent = label;
      Object.assign(button.style,{padding:"8px 12px",border:"1px solid #555",borderRadius:"4px",background:"#fff",color:"#222",font:"inherit",cursor:"pointer"});
      button.addEventListener("click", function(){ save(value); box.remove(); if(value==="allow") start(); else stop(); });
      buttons.append(button);
    }
    document.body.append(box);
  }
  function init() {
    const pref = document.createElement("button"); pref.type = "button"; pref.textContent = T.settings;
    Object.assign(pref.style,{border:"0",background:"transparent",color:"inherit",font:"12px/1.4 system-ui,sans-serif",textDecoration:"underline",cursor:"pointer",padding:"6px"});
    pref.addEventListener("click",ui);
    if (safePage || path === "/privacidad/") (document.querySelector("footer") || document.body).append(pref);
    if (read() === "allow") start();
    else if (safePage && read() !== "deny") ui();
  }
  if(document.readyState === "loading") document.addEventListener("DOMContentLoaded",init,{once:true}); else init();
})();
