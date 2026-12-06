/* ---------- KruAu bridge v2: when a kit game ends, tell the KruAu page (parent) the result; KruAu awards points. v2: fills the name box with the logged-in nickname ---------- */
(function(){
  if (window.KRUAU_BRIDGE) return;
  const inFrame = window.parent && window.parent !== window;
  const folder = (location.pathname.match(/\/games\/([^/]+)/) || [])[1] || document.title;
  const send = msg => { if (inFrame) try { window.parent.postMessage(Object.assign({v:1, game:folder, title:document.title}, msg), "*"); } catch (e) {} };
  const box = () => { let b = document.getElementById("kWallet"); if (!b){ const st = document.getElementById("kStars"); if (!st) return null; b = document.createElement("div"); b.id = "kWallet"; b.style.cssText = "margin:8px auto 4px;padding:10px 12px;border-radius:14px;background:#0F172A;color:#FDE68A;font-weight:700;text-align:center;line-height:1.6;max-width:420px"; st.parentNode.insertBefore(b, st.nextSibling); } return b; };
  /* no reply from KruAu within 12 s (points off / not KruAu / offline) -> hide the box */
  let waitT = 0;
  const wait = () => { clearTimeout(waitT); waitT = setTimeout(() => { const b = document.getElementById("kWallet"); if (b) b.remove(); }, 12000); };
  /* generic API for games that are not built on the kit: KRUAU_BRIDGE.report({level:1-3, stars:1-3, acc:0-100, sig}) • stars(percent) = 3 (>=90) / 2 (>=70) / 1 */
  window.KRUAU_BRIDGE = {report: r => send(Object.assign({type:"kruau:result"}, r)), stars: p => p >= 90 ? 3 : p >= 70 ? 2 : 1};
  window.addEventListener("message", e => {
    const d = e.data || {}; if (e.source !== window.parent || !d || typeof d.type !== "string") return;
    if (d.type === "kruau:student"){ const n = document.getElementById("kName"); if (n && !n.value.trim() && d.nick){ n.value = String(d.nick).slice(0, 20); n.dispatchEvent(new Event("input", {bubbles:true})); } return; }
    if (!/^kruau:(awarded|no-points|need-login)$/.test(d.type)) return;
    clearTimeout(waitT);
    const b = box(); if (!b) return;
    if (d.type === "kruau:awarded") b.innerHTML = `🪙 +${d.points} แต้ม เข้าบัญชี${d.name ? " " + d.name : ""}<br><span style="color:#fff">มีทั้งหมด ${Number(d.balance || 0).toLocaleString()} แต้ม</span>${d.note ? `<br><small style="color:#CBD5E1;font-weight:500">${d.note}</small>` : ""}`;
    else if (d.type === "kruau:no-points") b.innerHTML = `🪙 <span style="color:#fff">${d.note || "รอบนี้ไม่ได้แต้ม"}</span>`;
    else if (d.type === "kruau:need-login") b.innerHTML = `🔐 <span style="color:#fff">เข้าสู่ระบบที่ปุ่ม 🪙 มุมขวาบนของเว็บครูอู๋ แล้วเล่นรอบหน้าจะได้แต้มสะสม</span>`;
  });
  let tries = 0;
  function hook(){
    const r = document.getElementById("kResult");
    if (!r){ if (++tries < 40) setTimeout(hook, 600); return; }
    let sent = "";
    new MutationObserver(() => {
      if (!r.classList.contains("open")) return;
      const sig = ["kResTitle", "kResBody", "kRank"].map(id => (document.getElementById(id) || {}).textContent).join("|");
      if (sig === sent) return; sent = sig;
      const stars = r.querySelectorAll("#kStars span:not(.off)").length || 1;
      const m = ((document.getElementById("kHLevel") || {}).textContent || "").match(/(\d)/), level = m ? +m[1] : 1;
      const a = ((document.getElementById("kResBody") || {}).textContent || "").match(/ความเข้าใจ\s*(\d+)%/), acc = a ? +a[1] : null;
      if (!inFrame){ const b = box(); if (b) b.innerHTML = `🪙 <span style="color:#fff">เล่นผ่านเว็บครูอู๋ เพื่อเก็บแต้มเข้าบัญชีนะ</span>`; return; }
      const b = box(); if (b) b.innerHTML = `🪙 <span style="color:#fff">กำลังบันทึกแต้ม…</span>`;
      wait();
      let h = 5381; for (let i = 0; i < sig.length; i++) h = (h * 33 + sig.charCodeAt(i)) >>> 0;
      send({type:"kruau:result", level, stars, acc, sig:folder + ":" + h.toString(36) + ":" + sig.length});
    }).observe(r, {attributes:true, attributeFilter:["class"]});
  }
  const hello = () => { send({type:"kruau:hello"}); hook(); };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", hello); else hello();
})();
