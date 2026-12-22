/* ---------- KruAu shell v1 ----------
   Layout layer added to every game by tools/shell.py (do not edit inside a game folder: edit tools/kruau-shell.js and rerun the script).
   - kit games: wraps KIT.mount; does not change play rules, scores, content or saved leaderboards
   - one top bar (inside KruAu the KruAu bar shows the title, so the kit bar is hidden)
   - start screen fits the screen: intro + name + levels on the left, how to play / scores on the right
   - remembers the player's name across games on this device ("kruau-player"); "ไม่ใช่ฉัน" switches player
   - play screen: the game area is scaled to fit the free space; fullscreen button */
(function(){
  if (window.KRUAU_SHELL) return;
  const d = document, root = d.documentElement;
  /* data-nozoom (set by shell.py): the game uses pointer positions (drag, aim, draw) -> never zoom it */
  const noZoom = !!(d.currentScript && d.currentScript.hasAttribute("data-nozoom"));
  const inFrame = window.parent && window.parent !== window;
  const KEY = "kruau-player";
  const store = {
    get(){ try { return (localStorage.getItem(KEY) || "").slice(0, 20); } catch (e) { return ""; } },
    set(v){ try { v ? localStorage.setItem(KEY, v) : localStorage.removeItem(KEY); } catch (e) {} }
  };
  if (inFrame) root.classList.add("kx-frame");

  /* ---- fullscreen ---- */
  const FS_ON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>';
  const FS_OFF = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5"/></svg>';
  const fsEl = () => d.fullscreenElement || d.webkitFullscreenElement;
  function toggleFull(){
    if (fsEl()) { (d.exitFullscreen || d.webkitExitFullscreen).call(d); return; }
    const req = root.requestFullscreen || root.webkitRequestFullscreen;
    const fallback = () => { if (inFrame) window.open(location.href, "_blank", "noopener"); };
    if (!req || !(d.fullscreenEnabled || d.webkitFullscreenEnabled)) return fallback();
    try { const p = req.call(root); if (p && p.catch) p.catch(fallback); } catch (e) { fallback(); }
  }
  function tools(withSound){
    const t = d.createElement("div");
    t.className = "kx-tools";
    t.innerHTML = (withSound ? '<button type="button" class="kx-snd" aria-pressed="true" aria-label="เสียงเปิด" title="เสียงเปิด">🔊</button>' : "")
      + '<button type="button" class="kx-fs" aria-label="เต็มจอ" title="เต็มจอ">' + FS_ON + '</button>';
    const fs = t.querySelector(".kx-fs");
    fs.onclick = toggleFull;
    const paint = () => { const on = !!fsEl(); fs.innerHTML = on ? FS_OFF : FS_ON; fs.title = on ? "ออกจากเต็มจอ" : "เต็มจอ"; fs.setAttribute("aria-label", fs.title); };
    d.addEventListener("fullscreenchange", paint); d.addEventListener("webkitfullscreenchange", paint);
    return t;
  }

  /* ---- kit games ---- */
  function kit(cfg){
    const $ = id => d.getElementById(id);
    const st = $("kStart"), game = $("kGame"), name = $("kName"), lv = $("kLevels");
    if (!st || !game || !name || !lv) return;
    root.classList.add("kx");
    if (noZoom) root.classList.add("kx-nozoom");

    /* sound + fullscreen: in KruAu float at the top right, alone they sit in the game's own top bar */
    const snd = $("kSound"), t = tools(!!snd);
    if (snd){
      const b = t.querySelector(".kx-snd");
      const sync = () => { const on = snd.getAttribute("aria-pressed") !== "false"; b.textContent = on ? "🔊" : "🔇"; b.title = on ? "เสียงเปิด" : "เสียงปิด"; b.setAttribute("aria-label", b.title); b.setAttribute("aria-pressed", on); };
      b.onclick = () => { snd.click(); sync(); };
      sync();
    }
    const bar = d.querySelector(".topbar");
    if (inFrame || !bar){ t.classList.add("kx-float"); d.body.appendChild(t); }
    else bar.appendChild(t);
    const top = () => root.style.setProperty("--kx-top", (!inFrame && bar ? bar.offsetHeight : 0) + "px");
    top(); addEventListener("resize", top);
    if (bar && window.ResizeObserver) new ResizeObserver(top).observe(bar);

    /* start screen: levels under the intro, how to play / scores as tabs on the right */
    const hero = st.querySelector(".hero"), two = st.querySelector(".two-col");
    const box = d.createElement("section");
    box.className = "kx-levels";
    box.setAttribute("aria-label", "เลือกด่าน");
    box.innerHTML = "<h2>🎯 เลือกด่าน</h2>";
    hero.after(box); box.appendChild(lv);
    const panels = two ? [...two.querySelectorAll(":scope > .panel")] : [];
    /* kit "เล่นในห้องเรียน" box (duel / team quiz) becomes a third tab instead of pushing the page down */
    const cls = st.querySelector(":scope > .cls-panel");
    if (two && cls && panels.length === 2){ two.appendChild(cls); panels.push(cls); }
    let pick = () => {};
    if (panels.length >= 2){
      const names = ["📖 วิธีเล่น", panels.length > 2 ? "🏆 คะแนน" : "🏆 ตารางคะแนน", "🏫 เล่นทั้งห้อง"];
      const tabs = d.createElement("div");
      tabs.className = "kx-tabs"; tabs.setAttribute("role", "tablist");
      tabs.innerHTML = panels.map((p, k) => `<button type="button" role="tab" aria-selected="${k === 0}">${names[k]}</button>`).join("");
      two.prepend(tabs);
      pick = i => { [...tabs.children].forEach((b, k) => { b.setAttribute("aria-selected", k === i); panels[k].classList.toggle("kx-off", k !== i); }); };
      tabs.onclick = e => { const b = e.target.closest("button"); if (b) pick([...tabs.children].indexOf(b)); };
      pick(0);
    }

    /* player name: remembered on this device for every game; logged-in KruAu students get their nickname */
    const row = st.querySelector(".name-row");
    const who = d.createElement("div");
    who.className = "kx-who"; who.hidden = true;
    who.innerHTML = '<span>เล่นในชื่อ</span><b></b><button type="button">ไม่ใช่ฉัน</button>';
    row.after(who);
    const fill = v => { name.value = v; name.dispatchEvent(new Event("input", {bubbles:true})); };
    const showWho = v => { fill(v); who.querySelector("b").textContent = "🐱 " + v; row.hidden = true; who.hidden = false; };
    who.querySelector("button").onclick = () => { store.set(""); fill(""); who.hidden = true; row.hidden = false; name.focus(); };
    lv.addEventListener("click", e => { const v = name.value.trim(); if (e.target.closest("[data-level]") && v){ store.set(v); who.querySelector("b").textContent = "🐱 " + v; } }, true);
    const saved = store.get();
    if (saved) showWho(saved);
    addEventListener("message", e => {
      const m = e.data || {};
      if (e.source === window.parent && m.type === "kruau:student" && m.nick) showWho(String(m.nick).slice(0, 20));
    });

    /* the game added its own boxes to the start screen (class data, chapter picker...): left column flows, page may scroll */
    const KNOWN = n => n === hero || n === box || n === two || n.matches(".section-title");
    const extra = () => st.classList.toggle("kx-extra", [...st.children].some(n => !KNOWN(n)));
    extra();
    new MutationObserver(extra).observe(st, {childList:true});

    /* back from a game: show the score table */
    let played = false;
    new MutationObserver(() => {
      if (!game.classList.contains("hidden")) played = true;
      else if (played && !st.classList.contains("hidden")){ played = false; pick(1); }
    }).observe(game, {attributes:true, attributeFilter:["class"]});

    /* play screen: scale the game area to the free space (0.85x - 1.7x); too tall even at 0.85x -> 1x and it scrolls */
    const stage = $("kStage");
    let raf = 0;
    /* height of the column: boxes + their margins (not the auto margins that centre it) + gaps */
    const colH = kids => kids.reduce((a, k, i) => { const c = getComputedStyle(k);
      return a + k.getBoundingClientRect().height + (i ? parseFloat(c.marginTop) || 0 : 0) + (i < kids.length - 1 ? parseFloat(c.marginBottom) || 0 : 0); }, 0)
      + (parseFloat(getComputedStyle(stage).rowGap) || 0) * (kids.length - 1);
    function fit(){
      raf = 0;
      if (game.classList.contains("hidden")) return;
      const kids = [...stage.children].filter(k => k.offsetParent !== null);
      stage.style.setProperty("--kx-fit", 1);
      kids.forEach(k => { if (k.dataset.kxBoard){ k.style.maxWidth = k.style.marginInline = ""; delete k.dataset.kxBoard; } });
      if (!kids.length || stage.querySelector(":scope > .arena, canvas")) return;
      const room = stage.clientHeight - 8;
      let h = colH(kids);
      /* a square board (aspect-ratio) taller than the screen: make it as big as the screen height allows */
      if (h > room){
        const b = kids.find(k => { const r = getComputedStyle(k).aspectRatio; return r && r !== "auto"; });
        if (b){
          const r = b.getBoundingClientRect(), want = room - (h - r.height);
          if (want >= 220){ b.dataset.kxBoard = 1; b.style.maxWidth = Math.floor(want * r.width / r.height) + "px"; b.style.marginInline = "auto"; h = colH(kids); }
        }
      }
      /* drag / aim / draw games use pointer positions: never zoom them */
      if (noZoom) return;
      const w = Math.max(...kids.map(k => k.getBoundingClientRect().width));
      if (!h || !w) return;
      let f = Math.min(1.7, room / h, Math.max(1, (stage.clientWidth - 24) / w));
      /* needs less than 0.85x to fit: shrinking would only make text small and it would still scroll -> keep 1x */
      if (f < .85) f = 1;
      stage.style.setProperty("--kx-fit", f.toFixed(3));
    }
    const refit = () => { if (!raf) raf = requestAnimationFrame(fit); };
    /* new round (stage children replaced) -> fit again; content grew past the screen -> shrink */
    new MutationObserver(list => {
      if (list.some(r => r.target === stage)) return refit();
      if (stage.scrollHeight > stage.clientHeight + 2) refit();
    }).observe(stage, {childList:true, subtree:true});
    /* pictures loading / boxes opening change the size without a DOM change -> fit again (at most ~8 times a second) */
    if (window.ResizeObserver){
      let last = 0;
      const ro = new ResizeObserver(() => { const t = Date.now(); if (t - last > 120){ last = t; refit(); } });
      const watch = () => { ro.disconnect(); [...stage.children].forEach(k => ro.observe(k)); };
      new MutationObserver(watch).observe(stage, {childList:true});
      watch();
    }
    new MutationObserver(refit).observe(game, {attributes:true, attributeFilter:["class"]});
    addEventListener("resize", refit);
    d.addEventListener("fullscreenchange", refit);
    window.KRUAU_SHELL.fit = refit;
  }

  window.KRUAU_SHELL = {v:1, fit(){}};
  const K = window.KIT;
  if (K && typeof K.mount === "function"){
    const mount = K.mount;
    K.mount = function(cfg){
      const r = mount.apply(this, arguments);
      try { kit(cfg || {}); } catch (e) { if (window.console) console.warn("kruau-shell", e); }
      return r;
    };
  } else {
    /* games outside the kit: only the fullscreen button (a game may give it a place: <span data-kx-tools></span>) */
    const add = () => {
      root.classList.add("kx-other");
      const t = tools(false), slot = d.querySelector("[data-kx-tools]");
      if (slot) slot.appendChild(t); else { t.classList.add("kx-float"); d.body.appendChild(t); }
    };
    if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", add); else add();
  }
})();
