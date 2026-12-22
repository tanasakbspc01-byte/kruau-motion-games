#!/usr/bin/env python3
"""แนะแนว ป.4 สไตล์ครูอู๋ — หน้ารวม (gd4-hub) + บทเรียนรายบท (gd4-chN-...)
ใช้หน้าตา/kit/เครื่องมือ (ปากกา กล้อง เลือกหน้า) จากสื่อคณิต ป.4 (m4-ch1-big-numbers)"""
import os, re, json, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
MEDIA = '/home/claude/kruau-motion-games/media'
SRC = MEDIA + '/m4-ch1-big-numbers'
HUBSRC = MEDIA + '/m4-math-hub'
PREFIX = 'kruau-gd4-'
MAIN = ':root{--main:#22A699;--main-deep:#15786F;--glow:#D3F4EF}'

CHAPTERS = [
    # (n, folder or None, icon, color, title, [subtopics], blurb)
    (1, 'gd4-ch1-me', '🪞', '#FF7A45', 'รู้จักตัวเอง', ['1.1 ฉันชอบอะไร', '1.2 ฉันถนัดอะไร', '1.3 จุดเด่นของฉัน', '1.4 สิ่งที่อยากพัฒนา']),
    (2, 'gd4-ch2-emotions', '💗', '#E8478B', 'อารมณ์ของฉัน', ['2.1 ชื่อของอารมณ์', '2.2 สัญญาณในร่างกาย', '2.3 วิธีสงบใจ', '2.4 เล่าให้คนที่ไว้ใจฟัง']),
    (3, 'gd4-ch3-friends', '🤝', '#3FA9F5', 'เพื่อนและการอยู่ร่วมกัน', ['3.1 ฟังและพูดอย่างสุภาพ', '3.2 ปฏิเสธอย่างสุภาพแต่หนักแน่น', '3.3 แก้ปัญหาเวลาทะเลาะ', '3.4 หยอกล้อหรือรังแก']),
    (4, 'gd4-ch4-study', '📚', '#9B6CF0', 'เรียนเก่งด้วยนิสัยดี', ['4.1 จัดเวลาและตารางทำการบ้าน', '4.2 จดงานไม่ให้ลืม', '4.3 เตรียมตัวสอบ', '4.4 ไม่ผัดวันประกันพรุ่ง กล้าถาม']),
    (5, 'gd4-ch5-safety', '🛡️', '#2ECC71', 'ปลอดภัยไว้ก่อน', ['5.1 ข้อมูลส่วนตัวออนไลน์', '5.2 คนแปลกหน้า', '5.3 ร่างกายของเราเป็นของเรา', '5.4 ผู้ใหญ่ที่ไว้ใจได้']),
    (6, 'gd4-ch6-dreams', '🌈', '#FFB020', 'ฝันและเป้าหมาย', ['6.1 ฉันฝันอยากเป็นอะไร', '6.2 ตั้งเป้าหมายเล็ก ๆ', '6.3 แบ่งเป้าหมายเป็นขั้น', '6.4 ติดตามผลและให้กำลังใจตัวเอง']),
]


def chapter_page(ch, slides_html, js, used_imgs):
    n, folder, icon, color, title, subs = ch
    src = open(SRC + '/index.html', encoding='utf-8').read()
    head = src[:src.index('<main class="stage">')]
    head = re.sub(r':root\{--main:[^}]*\}', MAIN, head, count=1)
    head = re.sub(r'<title>[^<]*</title>', f'<title>บทที่ {n} {title} · แนะแนว ป.4 สไตล์ครูอู๋</title>', head)
    head = re.sub(r'<span class="logo">[^<]*</span>', f'<span class="logo">{icon}</span>', head)
    head = re.sub(r'<div class="ttl">.*?</div>', f'<div class="ttl"><b>บทที่ {n} {title}</b><small>แนะแนว ป.4 · สไตล์ครูอู๋</small></div>', head, flags=re.S)
    head = head.replace('href="../m4-math-hub/" aria-label="หน้ารวม ป.4" title="หน้ารวม ป.4"', 'href="../gd4-hub/" aria-label="หน้ารวมแนะแนว ป.4" title="หน้ารวมแนะแนว ป.4"')
    head = head.replace('</style>\n</head>', GD_CSS + '\n</style>\n</head>', 1)
    assert 'gd4-hub' in head and 'แนะแนว' in head
    tail_nav = src[src.index('</main>'):src.index('<script src="kit.js"></script>')]
    tools = src[src.index('/* ---------- ปากกาเขียนบนสไลด์ (ใช้ได้'):src.rindex('</script>')]
    after = src[src.rindex('</script>') + len('</script>'):]
    html = (head + '<main class="stage">\n' + slides_html + '\n' + tail_nav +
            '<script src="kit.js"></script>\n<script>\n' +
            f'var LESSON_ID = "{folder}", STORE_PREFIX = "{PREFIX}";\n' + BASE_JS + js + '\n' + tools + '</script>' + after)
    d = MEDIA + '/' + folder
    os.makedirs(d, exist_ok=True)
    for f in ['kit.js', 'kit.css'] + used_imgs:
        shutil.copy(SRC + '/' + f, d + '/' + f)
    open(d + '/index.html', 'w', encoding='utf-8').write(html)
    print('built', folder, html.count('<section class="slide"'), 'slides')


GD_CSS = r'''
/* ---- แนะแนว ---- */
.emo{display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(min(100%,150px),1fr))}
.emo button{background:#fff;border:3px solid var(--c);border-radius:20px;box-shadow:0 4px 0 var(--c);padding:10px 8px;display:flex;flex-direction:column;align-items:center;gap:2px;font:inherit;font-weight:700;font-size:clamp(1.05rem,2.8vw,1.25rem);color:var(--ink)}
.emo button .e{font-size:clamp(2.6rem,6vw,3.4rem);line-height:1.1}
.emo button small{font-weight:600;color:var(--ink-soft);font-size:.8rem;line-height:1.3}
.emo button.sel{background:var(--c);color:#fff;transform:translateY(-3px)}.emo button.sel small{color:#fff}
.say{background:#fff;border:3px dashed var(--main);border-radius:18px;padding:12px 16px;font-size:clamp(1.05rem,2.8vw,1.25rem);line-height:1.65;min-height:3.2em}
.big-q{font-size:clamp(1.15rem,3.2vw,1.45rem);font-weight:700;line-height:1.6}
.body-wrap{display:grid;grid-template-columns:minmax(220px,40%) 1fr;gap:16px;align-items:center}
@media (max-width:700px){.body-wrap{grid-template-columns:1fr}}
.body-wrap svg{width:100%;max-height:min(58vh,460px)}
.body-wrap .hs{cursor:pointer}
.body-wrap .hs circle{transition:transform .2s;transform-box:fill-box;transform-origin:center}
.body-wrap .hs.on circle{fill:var(--main)}
.breath{display:flex;flex-direction:column;align-items:center;gap:12px}
.breath .ball{width:min(46vw,240px);height:min(46vw,240px);border-radius:50%;display:grid;place-items:center;text-align:center;font-weight:700;font-size:clamp(1.2rem,3.4vw,1.6rem);color:#fff;
 background:radial-gradient(circle at 35% 30%,#8FE6DA,var(--main) 70%);box-shadow:0 0 0 10px var(--glow);transform:scale(.6);transition:transform 4s ease-in-out}
.breath .ball.in{transform:scale(1)}
.breath .cnt{font-size:clamp(2.6rem,9vw,4.4rem);font-weight:700;color:var(--main-deep);min-height:1.2em;line-height:1.2}
.light3{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
@media (max-width:560px){.light3{grid-template-columns:1fr}}
.light3 .card{text-align:center}
.light3 .dot{width:70px;height:70px;border-radius:50%;margin:0 auto 6px;box-shadow:inset 0 -6px 0 rgba(0,0,0,.15)}
.hand{display:grid;grid-template-columns:minmax(180px,34%) 1fr;gap:16px;align-items:center}
@media (max-width:700px){.hand{grid-template-columns:1fr}}
.hand svg{width:100%;max-height:min(50vh,360px)}
.fields{display:grid;gap:8px}
.fields label{display:flex;gap:8px;align-items:center;font-weight:700;font-size:clamp(1rem,2.6vw,1.15rem)}
.fields label span{flex:none;width:2.2em;height:2.2em;border-radius:50%;display:grid;place-items:center;color:#fff;background:var(--c)}
.fields input,.fields textarea{flex:1;min-width:0;font:inherit;font-size:clamp(1rem,2.6vw,1.15rem);padding:8px 12px;border:3px solid var(--line);border-radius:14px}
.fields input:focus,.fields textarea:focus{outline:none;border-color:var(--main)}
.frame{background:#fff;border-radius:18px;border:3px solid var(--line);padding:12px 16px;font-size:clamp(1.1rem,3vw,1.35rem);line-height:2}
.frame u{text-decoration:none;border-bottom:3px dotted var(--main);padding:0 1.6em}
.alert{background:#FFF0F4;border:3px solid #E8478B;border-radius:18px;padding:12px 16px;font-size:clamp(1.05rem,2.8vw,1.22rem);line-height:1.6;display:flex;gap:12px;align-items:center}
.alert .e{font-size:2.4rem;flex:none}
.sum3{display:grid;gap:10px}
.sum3 div{background:#fff;border-left:10px solid var(--c);border-radius:16px;padding:12px 16px;font-size:clamp(1.15rem,3.2vw,1.45rem);font-weight:700;line-height:1.5;box-shadow:0 3px 0 var(--line)}
.done-chip{display:inline-block;background:var(--good);color:#fff;border-radius:999px;padding:4px 14px;font-weight:700}
.flip{min-height:var(--fh,170px)}
.fields label.nolbl span{display:none}
.out{margin-top:8px;font-size:clamp(1.02rem,2.7vw,1.2rem);line-height:1.6}
.act{background:#fff;border:3px solid var(--line);border-radius:20px;padding:12px 14px}
.opts.s button{font-size:clamp(.98rem,2.5vw,1.1rem)}.opts.s button .e{font-size:clamp(2rem,5vw,2.6rem)}
.tbl{width:100%;border-collapse:separate;border-spacing:0;background:#fff;border-radius:16px;overflow:hidden;border:3px solid var(--line);font-size:clamp(1rem,2.6vw,1.15rem)}
.tbl th{background:var(--main);color:#fff;padding:8px}.tbl td{padding:8px 10px;border-top:2px solid var(--line);vertical-align:top;line-height:1.5}
.big-e{font-size:clamp(3rem,8vw,4.4rem);line-height:1.1}
.steps4{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,170px),1fr));gap:10px;counter-reset:st}
.steps4>div{background:#fff;border:3px solid var(--c,var(--main));border-radius:18px;padding:10px 12px;text-align:center;position:relative}
.steps4>div b{display:block;font-size:clamp(1.05rem,2.8vw,1.22rem)}
.steps4>div .e{font-size:2.4rem;display:block}
.hotline{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:10px}
.hotline div{background:#fff;border:4px solid var(--c);border-radius:20px;text-align:center;padding:10px}
.hotline b{display:block;font-size:clamp(2.4rem,7vw,3.4rem);color:var(--c);line-height:1.1}
'''

BASE_JS = r'''
/* กิจกรรมที่ไม่มีคำตอบผิด: ทำเสร็จแล้วได้คะแนนเต็ม 1 */
function actDone(name, box, msg) {
  var first = !Kit.score[name];
  Kit.score[name] = [1, 1];
  if (box) box.innerHTML = (msg || '') + ' <span class="done-chip">⭐ ทำกิจกรรมแล้ว</span>';
  if (first) { Kit.sound.good(); Kit.toast && Kit.toast('⭐ ทำกิจกรรมเสร็จ เก่งมาก!'); }
}
/* กิจกรรมทั่วไป: <div data-act="ชื่อ" data-min="1" data-msg="...{list}..."> มี .opts button / input / [data-done] / .out */
function setupActs() {
  Array.prototype.forEach.call(document.querySelectorAll('[data-act]'), function (box) {
    var name = box.getAttribute('data-act'), min = +(box.getAttribute('data-min') || 1), out = box.querySelector('.out'),
      single = box.hasAttribute('data-single'), btns = box.querySelectorAll('.opts button'), ins = box.querySelectorAll('input,textarea'), KEY = 'kruau-gd4-w-' + name;
    Array.prototype.forEach.call(btns, function (b) {
      b.onclick = function () {
        if (single) Array.prototype.forEach.call(btns, function (x) { if (x !== b) x.classList.remove('sel'); });
        b.classList.toggle('sel'); Kit.sound.tap();
        var t = b.getAttribute('data-tip'); if (t && out && b.classList.contains('sel')) out.innerHTML = t;
      };
    });
    try { var sv = JSON.parse(localStorage.getItem(KEY) || '[]'); sv.forEach(function (v, i) { if (ins[i]) ins[i].value = v; }); } catch (e) {}
    var d = box.querySelector('[data-done]'); if (!d) return;
    d.onclick = function () {
      var sel = Array.prototype.map.call(box.querySelectorAll('.opts .sel'), function (b) { return b.getAttribute('data-v') || b.textContent.trim(); });
      var vals = Array.prototype.map.call(ins, function (x) { return x.value.trim(); });
      if (ins.length) try { localStorage.setItem(KEY, JSON.stringify(vals)); } catch (e) {}
      var all = sel.concat(vals.filter(Boolean));
      if (all.length < min) { if (out) out.innerHTML = '✍️ เลือกหรือเขียนอย่างน้อย ' + min + ' อย่างก่อนนะ'; return; }
      actDone(name, out, (box.getAttribute('data-msg') || 'เยี่ยมมาก!').replace('{list}', '<b>' + all.join(' · ') + '</b>'));
    };
  });
}
/* จำดาวที่ได้ไว้ให้หน้ารวมแสดง (บทละ 3 ดวง) */
(function () {
  var fin = Kit.final;
  Kit.final = function (sl) {
    fin(sl);
    var box = sl.querySelector('[data-score]');
    if (!Kit.score.main) {
      if (box) box.insertAdjacentHTML('beforeend', '<p class="big-q">📝 ทำ <b>แบบทดสอบท้ายบท</b> ให้ครบก่อน แล้วดาวจะถูกบันทึกไว้ที่หน้ารวมนะ</p><button class="btn" onclick="Kit.go(Kit.slides.findIndex(function(s){return s.querySelector(\'[data-quiz]\')}))">ไปทำแบบทดสอบ ▶</button>');
      return;
    }
    try {
      var t = Kit.totals(); if (!t[1]) return;
      var k = STORE_PREFIX + LESSON_ID, old = JSON.parse(localStorage.getItem(k) || 'null'), s = Kit.starsFor(t[0], t[1]);
      if (!old || t[0] / t[1] > old.g / old.n) localStorage.setItem(k, JSON.stringify({ s: s, g: t[0], n: t[1] }));
    } catch (e) { /* เก็บไม่ได้ก็ไม่เป็นไร */ }
  };
  Kit.setup = function () {
    Array.prototype.forEach.call(document.querySelectorAll('[data-jump]'), function (b) {
      b.onclick = function () {
        var k = b.getAttribute('data-jump'), i = Kit.slides.findIndex(function (s) { return s.getAttribute('data-sec') === k; });
        if (i >= 0) { Kit.sound.tap(); Kit.go(i); }
      };
    });
    setupActs();
    if (window.SETUP) SETUP();
  };
})();
'''


def kru(img, name, text, fig=True):
    return f'<div class="kru{" fig" if fig else ""}"><span class="av"><img src="{img}" alt="ครูอู๋"></span><div class="bub"><b class="nm">{name}</b>{text}</div></div>'


def sec_badge(s):
    return f'<span class="secbadge">{s}</span>'


def slide(title, inner, attrs=''):
    return f'<section class="slide" data-title="{title}"{attrs}><div class="inner">\n{inner}\n</div></section>\n'


def flip(e, front, small, back, c):
    return f'<button class="flip" style="--c:{c}"><div class="fi"><div class="fa"><span class="e">{e}</span>{front}<small>{small}</small></div><div class="fb">{back}</div></div></button>'


# =================================================================== บทที่ 2
def build_ch2():
    ch = CHAPTERS[1]
    S = []
    S.append('''<section class="slide" data-title="หน้าปก"><div class="inner cover"><div class="cover4">
  <div class="txt">
    <span class="badge">แนะแนว ป.4 · บทที่ 2</span>
    <h1>อารมณ์ของฉัน</h1>
    <p class="sub">รู้จักใจตัวเอง ฟังสัญญาณจากร่างกาย และสงบใจได้ด้วยตัวเอง</p>
    <div class="card c-yellow goals" style="width:100%"><h3>🎯 เรียนจบแล้ว หนูจะ…</h3><ul>
      <li>บอก <b>ชื่ออารมณ์</b> ที่ตัวเองรู้สึกได้</li>
      <li>สังเกต <b>สัญญาณในร่างกาย</b> เวลาอารมณ์แรง ๆ มาเยือน</li>
      <li>ใช้ <b>วิธีสงบใจ</b> ได้ 3 วิธี: หายใจลึก ๆ · นับ 1–10 · พักก่อนพูด</li>
      <li>รู้ว่า <b>เล่าให้ใครฟัง</b> ได้ เมื่อรู้สึกไม่สบายใจ</li></ul></div>
    <div class="row"><button class="btn" onclick="Kit.go(1)">เริ่มเรียนกันเลย ▶</button></div>
  </div>
  <div class="pic"><img src="k5.webp" alt="ครูอู๋ ธนศักดิ์ แก้วถาวร"><span class="name">ครูอู๋ ธนศักดิ์ แก้วถาวร</span></div>
</div></div></section>
''')
    S.append(slide('สารบัญ', '''<h2 class="h"><span class="e">🗺️</span>เส้นทางการเรียนบทที่ 2</h2>
''' + kru('k1.webp', 'ครูอู๋ชวนเรียน', 'ทุกคนมีอารมณ์ ทั้งดีใจ เศร้า โกรธ กลัว เป็นเรื่อง <b>ปกติ</b> ไม่มีอารมณ์ไหนผิดเลย วันนี้เรามาฝึก <b>ดูแลใจตัวเอง</b> กันนะ 💗') + '''
<div class="toc"><button data-jump="1"><span class="e">🏷️</span><span>2.1 ชื่อของอารมณ์</span></button><button data-jump="2"><span class="e">🫀</span><span>2.2 สัญญาณในร่างกาย</span></button><button data-jump="3"><span class="e">🫧</span><span>2.3 วิธีสงบใจ</span></button><button data-jump="4"><span class="e">👂</span><span>2.4 เล่าให้คนที่ไว้ใจฟัง</span></button><button data-jump="quiz"><span class="e">📝</span><span>สรุปและแบบทดสอบ</span></button></div>'''))

    # ---- 2.1 ----
    EMO = [('😄', 'ดีใจ', 'ได้ของขวัญ เล่นเกมชนะ', '#FFB020'), ('😢', 'เศร้า', 'ของเล่นพัง เพื่อนย้ายโรงเรียน', '#3FA9F5'),
           ('😠', 'โกรธ', 'โดนแซงคิว โดนแย่งของ', '#FF5C7A'), ('😨', 'กลัว', 'ฟ้าร้องดัง ๆ อยู่คนเดียวในที่มืด', '#9B6CF0'),
           ('🤩', 'ตื่นเต้น', 'พรุ่งนี้ไปทัศนศึกษา', '#FF7A45'), ('😟', 'กังวล', 'พรุ่งนี้สอบ ลืมทำการบ้าน', '#14B8A6'),
           ('😳', 'อาย', 'ออกไปพูดหน้าห้อง', '#FF7EB6'), ('😑', 'เบื่อ', 'รอนาน ๆ ไม่มีอะไรทำ', '#8A8F98')]
    S.append(slide('อารมณ์มีชื่อ', sec_badge('2.1 ชื่อของอารมณ์') + '''
<h2 class="h"><span class="e">🏷️</span>อารมณ์ก็มีชื่อ เหมือนเพื่อน ๆ</h2>
<div class="emo">''' + ''.join(f'<button style="--c:{c}" data-say="{n}|{x}"><span class="e">{e}</span>{n}<small>{x}</small></button>' for e, n, x, c in EMO) + '''</div>
<div class="say" id="emoSay">👆 แตะหน้าอารมณ์ แล้วลองเล่าว่า หนูเคยรู้สึกแบบนี้ตอนไหน</div>''', ' data-sec="1"'))
    S.append(slide('ทุกอารมณ์ปกติ', sec_badge('2.1 ชื่อของอารมณ์') + '''
<h2 class="h"><span class="e">💡</span>ทุกอารมณ์เป็นเรื่องปกติ</h2>
<div class="grid" style="--min:240px">
 <div class="card c-green"><h3>✅ ความรู้สึก ไม่มีผิด</h3><p>โกรธได้ เศร้าได้ กลัวได้ ทุกคนเป็นเหมือนกัน แม้แต่ผู้ใหญ่และคุณครู</p></div>
 <div class="card c-blue"><h3>🎮 แต่ "สิ่งที่ทำ" เราเลือกได้</h3><p>โกรธเพราะแพ้เกม → <b>ไม่</b> ขว้างจอยเกม แต่ <b>พักก่อน</b> แล้วค่อยเล่นใหม่</p></div>
 <div class="card c-purple"><h3>🏷️ บอกชื่ออารมณ์ได้ ใจเบาลง</h3><p>พูดว่า "ตอนนี้หนู <b>รู้สึกโกรธ</b>" ช่วยให้ตัวเองและคนอื่นเข้าใจได้ง่ายขึ้น</p></div>
</div>''' + kru('f4.webp', 'ครูอู๋ชวนคิด', 'อารมณ์เหมือน <b>สภาพอากาศ</b> มีแดด มีฝน มีพายุ แล้วก็ผ่านไป ☀️🌧️ ไม่ต้องกลัวอารมณ์ของตัวเองนะ')))
    S.append(slide('เช็กอินอารมณ์', sec_badge('2.1 ชื่อของอารมณ์ · กิจกรรม') + '''
<h2 class="h"><span class="e">🌡️</span>กิจกรรม: เช็กอินอารมณ์วันนี้</h2>
<p class="big-q">วันนี้ใจของหนูเป็นแบบไหน? แตะได้มากกว่า 1 อารมณ์ <small class="muted">(ไม่มีคำตอบผิดนะ)</small></p>
<div class="emo" id="checkin">''' + ''.join(f'<button style="--c:{c}" data-n="{n}"><span class="e">{e}</span>{n}</button>' for e, n, x, c in EMO) + '''</div>
<div class="row center"><button class="btn" id="ciDone">ส่งเช็กอิน ✔</button></div>
<div class="say" id="ciOut">ครูอยากรู้ว่าวันนี้หนูรู้สึกอย่างไร 💗</div>'''))
    SIT = [('🎮', 'เล่นเกมออนไลน์ แพ้ตอนเกือบชนะ', 'โกรธ · หงุดหงิด · เสียดาย', '#FF5C7A'), ('🧸', 'เพื่อนไม่ชวนเล่นด้วย', 'เศร้า · น้อยใจ · เหงา', '#3FA9F5'),
           ('🎤', 'ครูให้ออกไปเล่าเรื่องหน้าห้อง', 'ตื่นเต้น · อาย · กังวล', '#FF7EB6'), ('⭐', 'ครูชมว่าเขียนสวยขึ้นมาก', 'ดีใจ · ภูมิใจ', '#FFB020'),
           ('🌩️', 'ฟ้าผ่าดังตอนนอนคนเดียว', 'กลัว · ตกใจ', '#9B6CF0'), ('📝', 'ลืมทำการบ้าน เพิ่งนึกได้ตอนเช้า', 'กังวล · ตกใจ · กลัวโดนดุ', '#14B8A6')]
    S.append(slide('เดาอารมณ์', sec_badge('2.1 ชื่อของอารมณ์ · กิจกรรม') + '''
<h2 class="h"><span class="e">🃏</span>ถ้าเป็นหนู จะรู้สึกอย่างไร? · แตะการ์ด</h2>
<div class="grid" style="--min:230px">''' + ''.join(flip(e, t, 'แตะเพื่อดู', f'คนส่วนใหญ่อาจรู้สึก<br><b>{f}</b><br><small>หนูรู้สึกต่างไปก็ได้นะ</small>', c) for e, t, f, c in SIT) + '''</div>''' + kru('k7.webp', 'ครูอู๋ชวนคุย', 'เรื่องเดียวกัน แต่ละคนรู้สึก <b>ไม่เหมือนกัน</b> ก็ได้ ลองถามเพื่อนข้าง ๆ ว่ารู้สึกอย่างไร', False)))

    # ---- 2.2 ----
    PARTS = [('head', 110, 52, '🧠', 'หัว', 'ปวดหัว คิดวนไปวนมา คิดอะไรไม่ออก'), ('face', 110, 92, '😳', 'หน้า', 'หน้าร้อน หน้าแดง หน้าบึ้ง น้ำตาคลอ'),
             ('heart', 96, 160, '💓', 'หัวใจ', 'ใจเต้นแรง ใจเต้นเร็ว หายใจถี่'), ('tummy', 124, 205, '🦋', 'ท้อง', 'ท้องปั่นป่วน เหมือนมีผีเสื้อบินในท้อง'),
             ('hand', 44, 222, '✊', 'มือ', 'มือกำแน่น มือสั่น เหงื่อออกที่มือ'), ('leg', 132, 318, '🦵', 'ขา', 'ขาสั่น อยากวิ่งหนี หรือยืนนิ่งไม่ขยับ')]
    body = '''<svg viewBox="0 0 220 380" role="img" aria-label="ภาพร่างกายเด็ก">
<g fill="#FFE0C2" stroke="#7a4b2a" stroke-width="3" stroke-linejoin="round">
<path d="M78 300 L70 368 L100 368 L106 300Z M114 300 L120 368 L150 368 L142 300Z"/>
<path d="M66 124 Q110 108 154 124 L166 230 Q160 300 150 306 L70 306 Q60 300 54 230Z" fill="#9BE3D8"/>
<path d="M66 128 Q40 170 38 236" fill="none" stroke-width="20" stroke="#7a4b2a"/><path d="M66 128 Q40 170 38 236" fill="none" stroke-width="15" stroke="#FFE0C2"/>
<path d="M154 128 Q180 170 182 236" fill="none" stroke-width="20" stroke="#7a4b2a"/><path d="M154 128 Q180 170 182 236" fill="none" stroke-width="15" stroke="#FFE0C2"/>
<circle cx="110" cy="70" r="46"/>
</g>
<path d="M66 42 Q70 18 110 18 Q150 18 154 42 Q132 30 110 32 Q86 30 66 42Z" fill="#3b2416"/>
<circle cx="94" cy="70" r="4" fill="#3b2416"/><circle cx="126" cy="70" r="4" fill="#3b2416"/>
<path d="M98 92 Q110 100 122 92" fill="none" stroke="#c0392b" stroke-width="3" stroke-linecap="round"/>''' + ''.join(
        f'<g class="hs" data-p="{k}" tabindex="0" role="button" aria-label="{n}"><circle cx="{x}" cy="{y}" r="17" fill="#fff" stroke="var(--main)" stroke-width="3"/><text x="{x}" y="{y + 7}" text-anchor="middle" font-size="19">{e}</text></g>' for k, x, y, e, n, t in PARTS) + '</svg>'
    S.append(slide('สัญญาณในร่างกาย', sec_badge('2.2 สัญญาณในร่างกาย') + '''
<h2 class="h"><span class="e">🫀</span>ร่างกายส่งสัญญาณบอกอารมณ์</h2>
<div class="body-wrap"><div>''' + body + '''</div><div>
<div class="say" id="bodyOut">👈 แตะวงกลมบนร่างกาย ดูว่าตอนอารมณ์แรง ๆ เช่น <b>โกรธ กลัว ตื่นเต้น</b> ร่างกายจะเป็นอย่างไร</div>
''' + kru('k1.webp', 'ครูอู๋บอกเคล็ดลับ', 'ถ้าจับสัญญาณได้เร็ว เช่น <b>"เอ๊ะ มือเริ่มกำแน่นแล้ว"</b> เราจะหยุดได้ทัน ก่อนพูดหรือทำอะไรที่เสียใจทีหลัง 🛑', False) + '</div></div>', ' data-sec="2"'))
    S.append(slide('อารมณ์กับสัญญาณ', sec_badge('2.2 สัญญาณในร่างกาย') + '''
<h2 class="h"><span class="e">🔍</span>อารมณ์เดียวกัน สัญญาณต่างกันได้</h2>
<div class="grid" style="--min:220px">
 <div class="card c-red"><h3>😠 ตอนโกรธ</h3><p>หน้าร้อน ใจเต้นแรง มือกำแน่น เสียงดังขึ้น</p></div>
 <div class="card c-purple"><h3>😨 ตอนกลัว</h3><p>ใจเต้นเร็ว ขาสั่น ตัวเย็น อยากวิ่งหนี</p></div>
 <div class="card c-teal"><h3>😟 ตอนกังวล</h3><p>ท้องปั่นป่วน นอนไม่หลับ คิดวนไปวนมา</p></div>
 <div class="card c-blue"><h3>😢 ตอนเศร้า</h3><p>ตัวหนัก ไม่อยากทำอะไร น้ำตาไหล คอตีบ</p></div>
</div>
<div class="card c-yellow" style="margin-top:10px"><h3>🗣️ ถามตอบกับเพื่อน</h3><p class="big-q">"ครั้งล่าสุดที่หนูตื่นเต้นมาก ๆ ร่างกายเป็นอย่างไรบ้าง?"</p></div>'''))
    S.append(slide('บทบาทสมมติ ทำท่าทาง', sec_badge('2.2 สัญญาณในร่างกาย · กิจกรรม') + '''
<h2 class="h"><span class="e">🎭</span>กิจกรรม: เกมทายอารมณ์จากท่าทาง</h2>
<div class="card c-teal"><p class="big-q">1️⃣ ครูกดปุ่มสุ่มอารมณ์ ให้เพื่อน 1 คนดู (คนอื่นหลับตา)<br>2️⃣ เพื่อนแสดง <b>สีหน้าและท่าทาง</b> โดยไม่พูด<br>3️⃣ คนอื่นทายว่าเป็นอารมณ์อะไร สังเกตจากส่วนไหนของร่างกาย</p></div>
<div class="row center"><button class="btn" id="mimeBtn">🎲 สุ่มอารมณ์</button><button class="btn ghost" id="mimeHide">🙈 ซ่อน</button></div>
<div class="say center" id="mimeOut" style="font-size:clamp(2rem,6vw,3rem);text-align:center">❓</div>'''))

    # ---- 2.3 ----
    S.append(slide('3 วิธีสงบใจ', sec_badge('2.3 วิธีสงบใจ') + '''
<h2 class="h"><span class="e">🫧</span>3 วิธีสงบใจ ใช้ได้ทุกที่</h2>
<div class="grid" style="--min:220px">
 <div class="card c-teal center"><div style="font-size:52px">🎈</div><h3>1. หายใจลึก ๆ</h3><p>หายใจเข้าทางจมูกช้า ๆ ท้องพองเหมือนลูกโป่ง แล้วค่อย ๆ เป่าออกทางปาก</p></div>
 <div class="card c-blue center"><div style="font-size:52px">🔟</div><h3>2. นับ 1–10</h3><p>นับในใจช้า ๆ ให้ใจมีเวลาเย็นลง ก่อนจะทำอะไรต่อ</p></div>
 <div class="card c-purple center"><div style="font-size:52px">✋</div><h3>3. พักก่อนพูด</h3><p>เดินออกมาสักครู่ ดื่มน้ำ ล้างหน้า แล้วค่อยกลับไปคุยดี ๆ</p></div>
</div>''' + kru('k7.webp', 'ครูอู๋ชวนจำ', 'ใจร้อนเหมือน <b>น้ำเดือด</b> ถ้าพูดตอนนั้นจะลวกคนอื่น 🫖 รอให้เย็นลงก่อนนะ', False), ' data-sec="3"'))
    S.append(slide('ฝึกหายใจ', sec_badge('2.3 วิธีสงบใจ · กิจกรรม') + '''
<h2 class="h"><span class="e">🎈</span>กิจกรรม: ฝึกหายใจลูกโป่ง 3 รอบ</h2>
<div class="breath"><div class="ball" id="ball">พร้อมไหม?</div><div class="cnt" id="bCnt"></div>
<div class="row center"><button class="btn" id="bStart">▶ เริ่มหายใจพร้อมกัน</button></div>
<p class="muted center">ลูกโป่งพองขึ้น = หายใจเข้า 4 จังหวะ · ลูกโป่งแฟบลง = หายใจออก 4 จังหวะ</p><div id="bDone"></div></div>'''))
    S.append(slide('นับ 1 ถึง 10', sec_badge('2.3 วิธีสงบใจ · กิจกรรม') + '''
<h2 class="h"><span class="e">🔟</span>กิจกรรม: นับ 1–10 ช้า ๆ พร้อมกัน</h2>
<div class="breath"><div class="cnt" id="nCnt" style="font-size:clamp(5rem,18vw,9rem)">🤫</div>
<div class="row center"><button class="btn" id="nStart">▶ เริ่มนับ</button></div>
<p class="muted center">นับในใจ หรือกระซิบเบา ๆ ไปพร้อมกับตัวเลขบนจอ</p><div id="nDone"></div></div>'''))
    S.append(slide('ไฟจราจรใจ', sec_badge('2.3 วิธีสงบใจ') + '''
<h2 class="h"><span class="e">🚦</span>พักก่อนพูด ด้วย "ไฟจราจรใจ"</h2>
<div class="light3">
 <div class="card"><div class="dot" style="background:#EF4F5F"></div><h3>🔴 หยุด</h3><p>รู้ตัวว่าโกรธ หยุดมือ หยุดปาก</p></div>
 <div class="card"><div class="dot" style="background:#FFC93C"></div><h3>🟡 คิด</h3><p>หายใจลึก ๆ นับ 1–10 แล้วคิดว่าทำอะไรได้บ้าง</p></div>
 <div class="card"><div class="dot" style="background:#2ECC71"></div><h3>🟢 ทำ</h3><p>เลือกวิธีที่ไม่ทำร้ายใคร เช่น พูดดี ๆ หรือขอให้ครูช่วย</p></div>
</div>
<div class="case card c-blue" style="margin-top:10px"><h3>🎮 ตัวอย่าง</h3><p>เพื่อนกดออกจากเกมกลางคัน ทำให้ทีมแพ้ 😠<br>🔴 หยุด ไม่พิมพ์ด่าในแชท → 🟡 หายใจลึก ๆ คิดว่าเพื่อนอาจเน็ตหลุด → 🟢 ถามเพื่อนดี ๆ ว่า "เกิดอะไรขึ้นเหรอ"</p></div>'''))
    S.append(slide('บทบาทสมมติ สงบใจ', sec_badge('2.3 วิธีสงบใจ · กิจกรรม') + '''
<h2 class="h"><span class="e">🎭</span>กิจกรรม: บทบาทสมมติ ใช้ไฟจราจรใจ</h2>
<p class="big-q">จับคู่กับเพื่อน เลือก 1 สถานการณ์ แล้วแสดงให้ดูว่าจะ <b>หยุด → คิด → ทำ</b> อย่างไร</p>
<div class="grid" style="--min:230px">''' + ''.join(flip(e, t, 'แตะดูตัวอย่างวิธีทำ', b, c) for e, t, b, c in [
        ('🪑', 'เพื่อนแย่งที่นั่งที่หนูจองไว้', 'หายใจลึก ๆ แล้วพูดว่า "ที่นี่เราจองไว้นะ ขอคืนได้ไหม" ถ้าไม่ได้ ขอให้ครูช่วย', '#FF5C7A'),
        ('📱', 'น้องทำหน้าจอเกมของหนูหลุด', 'นับ 1–10 แล้วบอกน้องว่า "พี่โกรธนะ คราวหน้าขอก่อนนะ"', '#9B6CF0'),
        ('⚽', 'โดนเพื่อนล้อตอนเตะบอลพลาด', 'พักก่อนพูด เดินไปดื่มน้ำ ถ้ายังโดนล้อบ่อย ๆ เล่าให้ครูฟัง', '#3FA9F5'),
        ('✏️', 'ทำการบ้านไม่ได้ จนหงุดหงิด', 'หยุดพัก หายใจลึก ๆ แล้วค่อยถามพ่อแม่หรือครู', '#14B8A6')]) + '</div>'))

    # ---- 2.4 ----
    S.append(slide('เล่าแล้วใจเบา', sec_badge('2.4 เล่าให้คนที่ไว้ใจฟัง') + '''
<h2 class="h"><span class="e">👂</span>เล่าให้คนที่ไว้ใจฟัง ใจจะเบาลง</h2>
<div class="grid" style="--min:220px">
 <div class="card c-pink center"><div style="font-size:44px">🎒➡️🪶</div><h3>ความทุกข์เหมือนกระเป๋าหนัก</h3><p>แบกคนเดียวหนักมาก มีคนช่วยถือ ก็เบาลง</p></div>
 <div class="card c-green center"><div style="font-size:44px">💡</div><h3>ได้ความช่วยเหลือ</h3><p>ผู้ใหญ่อาจมีวิธีแก้ที่เราคิดไม่ถึง</p></div>
 <div class="card c-blue center"><div style="font-size:44px">💪</div><h3>การขอความช่วยเหลือ = กล้าหาญ</h3><p>ไม่ใช่เรื่องน่าอายเลย</p></div>
</div>
<div class="alert" style="margin-top:12px"><span class="e">🆘</span><div>ถ้ารู้สึก <b>แย่มาก</b> เศร้านาน ๆ หลายวัน หรือ <b>ถูกรังแก</b> ให้เล่าให้ <b>คุณครู</b> หรือ <b>พ่อแม่ ผู้ปกครอง</b> ฟังเสมอ ไม่ต้องเก็บไว้คนเดียวนะ</div></div>''', ' data-sec="4"'))
    S.append(slide('คนที่ไว้ใจได้', sec_badge('2.4 เล่าให้คนที่ไว้ใจฟัง') + '''
<h2 class="h"><span class="e">🧑‍🤝‍🧑</span>ใครคือคนที่ไว้ใจได้?</h2>
<div class="grid" style="--min:150px">''' + ''.join(f'<div class="card {c} center"><div style="font-size:42px">{e}</div><b>{t}</b></div>' for e, t, c in [('👨‍👩‍👧', 'พ่อแม่ ผู้ปกครอง', 'c-orange'), ('👩‍🏫', 'คุณครู', 'c-blue'), ('👵', 'ปู่ย่า ตายาย', 'c-purple'), ('🧑', 'พี่หรือญาติที่โตแล้ว', 'c-green')]) + '''</div>
<div class="card c-yellow" style="margin-top:10px"><h3>✅ คนที่ไว้ใจได้ คือ…</h3><p>ผู้ใหญ่ที่ <b>รู้จักเราจริง ๆ</b> รับฟัง ไม่ล้อเลียน และอยากให้เราปลอดภัย<br>⚠️ <b>คนแปลกหน้าในเกมออนไลน์</b> ไม่ใช่คนที่เราควรเล่าเรื่องส่วนตัวให้ฟัง</p></div>'''))
    S.append(slide('ประโยคเริ่มเล่า', sec_badge('2.4 เล่าให้คนที่ไว้ใจฟัง') + '''
<h2 class="h"><span class="e">💬</span>ไม่รู้จะเริ่มเล่ายังไง? ใช้ประโยคนี้</h2>
<div class="frame">"หนูรู้สึก <u></u> เพราะ <u></u><br>หนูอยากให้ช่วย <u></u> ค่ะ/ครับ"</div>
<div class="card c-green" style="margin-top:10px"><h3>🌟 ตัวอย่าง</h3><p class="big-q">"หนูรู้สึก <b>กังวล</b> เพราะ <b>พรุ่งนี้ต้องออกไปอ่านหน้าห้อง</b> หนูอยากให้ช่วย <b>ฟังหนูซ้อมอ่าน</b> ค่ะ"</p></div>
''' + kru('k1.webp', 'ครูอู๋บอก', 'เลือก <b>เวลาที่ผู้ใหญ่ว่าง</b> แล้วเล่า ถ้าคนแรกไม่ว่างฟัง <b>ไปเล่าคนอื่นต่อ</b> จนกว่าจะมีคนช่วยนะ', False)))
    S.append(slide('มือแห่งความไว้ใจ', sec_badge('2.4 เล่าให้คนที่ไว้ใจฟัง · ใบงาน') + '''
<h2 class="h"><span class="e">🖐️</span>ใบงาน: มือแห่งความไว้ใจ</h2>
<div class="hand"><div><svg viewBox="0 0 200 230" aria-hidden="true">
<g fill="#FFE0C2" stroke="#7a4b2a" stroke-width="4" stroke-linejoin="round" stroke-linecap="round">
<path d="M52 222 L52 150 Q30 130 22 104 Q18 92 28 90 Q38 88 46 104 L58 126 L58 52 Q58 40 69 40 Q80 40 80 52 L80 116 L82 30 Q82 18 94 18 Q106 18 106 30 L106 116 L110 38 Q110 26 122 26 Q134 26 134 38 L132 120 L140 66 Q142 54 153 56 Q164 58 162 70 L152 150 Q148 190 136 222Z"/></g>
<g font-family="Mali,sans-serif" font-weight="700" font-size="16" fill="#fff" text-anchor="middle">
<circle cx="34" cy="100" r="12" fill="#FF7A45"/><text x="34" y="106">1</text>
<circle cx="69" cy="56" r="12" fill="#3FA9F5"/><text x="69" y="62">2</text>
<circle cx="94" cy="34" r="12" fill="#9B6CF0"/><text x="94" y="40">3</text>
<circle cx="122" cy="42" r="12" fill="#2ECC71"/><text x="122" y="48">4</text>
<circle cx="152" cy="72" r="12" fill="#E8478B"/><text x="152" y="78">5</text></g></svg></div>
<div><p class="big-q" style="margin-bottom:6px">เขียนชื่อ <b>ผู้ใหญ่ที่ไว้ใจได้ 5 คน</b> ที่หนูเล่าเรื่องไม่สบายใจให้ฟังได้</p>
<div class="fields">''' + ''.join(f'<label style="--c:{c}"><span>{i}</span><input id="tr{i}" maxlength="40" placeholder="{p}"></label>' for i, c, p in [(1, '#FF7A45', 'เช่น แม่'), (2, '#3FA9F5', 'เช่น ครูประจำชั้น'), (3, '#9B6CF0', 'เช่น ยาย'), (4, '#2ECC71', ''), (5, '#E8478B', '')]) + '''</div>
<div class="row" style="margin-top:8px"><button class="btn" id="trDone">✔ เขียนเสร็จแล้ว</button></div><div id="trOut"></div></div></div>
<p class="muted">✍️ ทำในสมุดก็ได้: วาดรูปมือ แล้วเขียนชื่อบนนิ้วทั้ง 5 · ชื่อที่พิมพ์บนจอเก็บไว้ในเครื่องนี้เท่านั้น</p>''', ' data-nofit'))

    # ---- สรุป + แบบทดสอบ ----
    S.append(slide('สรุป 3 บรรทัด', '''<h2 class="h"><span class="e">📌</span>สรุปบทที่ 2 ใน 3 บรรทัด</h2>
<div class="sum3">
 <div style="--c:#E8478B">💗 ทุกอารมณ์เป็นเรื่องปกติ บอกชื่ออารมณ์ได้ ใจจะเบาลง</div>
 <div style="--c:#22A699">🫧 รู้สัญญาณในร่างกาย แล้วสงบใจ: หายใจลึก ๆ · นับ 1–10 · พักก่อนพูด</div>
 <div style="--c:#3FA9F5">👂 รู้สึกแย่มากหรือถูกรังแก เล่าให้ครูหรือพ่อแม่ผู้ปกครองฟังเสมอ</div>
</div>
<div class="row center"><button class="btn" onclick="Kit.go(Kit.cur + 1)">ไปทำแบบทดสอบ 📝</button></div>''', ' data-sec="quiz"'))
    S.append(slide('แบบทดสอบ', '''<h2 class="h"><span class="e">📝</span>แบบทดสอบท้ายบท (8 ข้อ)</h2>
''' + kru('k10.webp', 'ครูอู๋เป็นกำลังใจ', 'แต่ละข้อถามว่า <b>"ควรทำอย่างไร"</b> ค่อย ๆ อ่านนะ ตอบผิดไม่เป็นไร อ่านเหตุผลแล้วจำไว้ 💪') + '''
<div data-quiz="main"></div>'''))
    S.append('''<section class="slide" data-title="สรุปดาว" data-final><div class="inner">
<h2 class="h"><span class="e">🌟</span>ดาวที่ได้ในบทที่ 2</h2>
<div class="card c-yellow center endpic"><img src="k9.webp" alt="ครูอู๋ชูถ้วยรางวัล"><div data-score></div></div>
<p class="center muted">ดาวมาจาก <b>กิจกรรมที่ทำเสร็จ</b> (เช็กอินอารมณ์ ฝึกหายใจ นับ 1–10 มือแห่งความไว้ใจ) และ <b>แบบทดสอบ</b></p>
<div class="row center"><button class="btn ghost" onclick="Kit.go(1)">🗺️ กลับสารบัญ</button><a class="btn" style="--c:var(--purple)" href="../gd4-hub/">🏠 หน้ารวมแนะแนว ป.4</a><a class="btn" href="../gd4-ch3-friends/">บทที่ 3 ▶</a></div>
<p class="credit center">สื่อการสอนโดย ครูอู๋ ธนศักดิ์ แก้วถาวร · KruAu ห้องเรียนแสนสนุก</p>
</div></section>''')

    QZ = [
        ('รู้สึกโกรธมากเพราะเพื่อนแซงคิว ควรทำอะไร <b>ก่อน</b>', 'หายใจลึก ๆ และนับ 1–10 ให้ใจเย็นลง', ['ผลักเพื่อนออกจากแถว', 'ตะโกนต่อว่าเพื่อนเสียงดัง', 'แซงคิวคืนให้สะใจ'], 'สงบใจก่อน แล้วค่อยพูดดี ๆ หรือบอกครู'),
        ('ข้อใดพูดถึงอารมณ์ได้ <b>ถูกต้อง</b>', 'ทุกอารมณ์เป็นเรื่องปกติ แต่เราเลือกได้ว่าจะทำอย่างไร', ['คนเก่งต้องไม่รู้สึกเศร้าเลย', 'ห้ามรู้สึกโกรธเด็ดขาด', 'ผู้ชายร้องไห้ไม่ได้'], 'ความรู้สึกไม่มีผิด สิ่งที่ทำต่างหากที่เราเลือกได้'),
        ('ข้อใดเป็น <b>สัญญาณในร่างกาย</b> ที่บอกว่าเรากำลังโกรธ', 'หน้าร้อน ใจเต้นแรง มือกำแน่น', ['อยากหาวนอน', 'หิวข้าว', 'ไม่รู้สึกอะไรเลย'], 'สังเกตสัญญาณได้เร็ว จะหยุดได้ทัน'),
        ('เพื่อนออกจากเกมกลางคันจนทีมแพ้ หนูควรทำอย่างไร', 'หยุด หายใจลึก ๆ แล้วถามเพื่อนดี ๆ ว่าเกิดอะไรขึ้น', ['พิมพ์ด่าเพื่อนในแชท', 'บอกทุกคนว่าอย่าเล่นกับเพื่อนคนนี้', 'ขว้างโทรศัพท์'], 'ใช้ไฟจราจรใจ หยุด → คิด → ทำ'),
        ('"พักก่อนพูด" หมายความว่าอย่างไร', 'ออกมาให้ใจเย็นลงก่อน แล้วค่อยกลับไปคุยดี ๆ', ['ไม่คุยกับเพื่อนอีกเลย', 'พูดทันทีที่โกรธ', 'แอบไปเล่าให้คนอื่นล้อเพื่อน'], 'พักเพื่อให้ใจสงบ ไม่ใช่หนีปัญหา'),
        ('ถูกเพื่อนล้อเลียนทุกวันจนไม่อยากมาโรงเรียน ควรทำอย่างไร', 'เล่าให้คุณครูหรือพ่อแม่ผู้ปกครองฟัง', ['เก็บไว้คนเดียว ไม่บอกใคร', 'ล้อเพื่อนกลับให้แรงกว่า', 'แกล้งป่วยไม่มาโรงเรียน'], 'ถูกรังแกต้องบอกผู้ใหญ่ที่ไว้ใจเสมอ'),
        ('ข้อใดคือ <b>คนที่ไว้ใจได้</b> ที่ควรเล่าเรื่องไม่สบายใจให้ฟัง', 'คุณครูประจำชั้น', ['คนที่เพิ่งรู้จักในเกมออนไลน์', 'คนแปลกหน้าที่ทักแชทมา', 'คนที่ชอบเอาเรื่องเราไปล้อ'], 'ผู้ใหญ่ที่รู้จักเราจริงและอยากให้เราปลอดภัย'),
        ('เห็นเพื่อนนั่งร้องไห้อยู่คนเดียว หนูควรทำอย่างไร', 'เข้าไปถามด้วยความห่วงใยและรับฟัง', ['หัวเราะเยาะ', 'ถ่ายรูปไปโพสต์', 'เดินผ่านไปเฉย ๆ แล้วเล่าให้คนอื่นล้อ'], 'รับฟังเพื่อน ถ้าเรื่องใหญ่ ชวนเพื่อนไปบอกครู')]
    js = 'Kit.quizzes.main = ' + json.dumps([{'q': q, 'c': [a] + d, 'a': 0, 'w': w} for q, a, d, w in QZ], ensure_ascii=False) + ';\n'
    js += 'var BODY = ' + json.dumps({k: [n, t, e] for k, x, y, e, n, t in PARTS}, ensure_ascii=False) + ';\n'
    js += 'var EMO = ' + json.dumps([[e, n] for e, n, x, c in EMO], ensure_ascii=False) + ';\n'
    js += CH2_JS
    chapter_page(ch, ''.join(S), js, ['k1.webp', 'k5.webp', 'k7.webp', 'k9.webp', 'k10.webp', 'f4.webp'])


CH2_JS = r'''
SETUP = function () {
  var $ = function (s) { return document.querySelector(s); };
  /* 2.1 แตะอารมณ์ */
  Array.prototype.forEach.call(document.querySelectorAll('[data-say]'), function (b) {
    b.onclick = function () {
      Array.prototype.forEach.call(b.parentNode.children, function (x) { x.classList.remove('sel'); }); b.classList.add('sel');
      var p = b.getAttribute('data-say').split('|'); Kit.sound.tap();
      $('#emoSay').innerHTML = 'อารมณ์ <b>' + p[0] + '</b> เช่น ' + p[1] + '<br>🗣️ หนูเคยรู้สึก<b>' + p[0] + '</b>ตอนไหน? เล่าให้เพื่อนฟังหน่อย';
    };
  });
  /* เช็กอินอารมณ์ */
  Array.prototype.forEach.call(document.querySelectorAll('#checkin button'), function (b) { b.onclick = function () { b.classList.toggle('sel'); Kit.sound.tap(); }; });
  $('#ciDone').onclick = function () {
    var sel = Array.prototype.map.call(document.querySelectorAll('#checkin .sel'), function (b) { return b.getAttribute('data-n'); });
    if (!sel.length) { $('#ciOut').innerHTML = '👆 แตะเลือกอย่างน้อย 1 อารมณ์ก่อนนะ'; return; }
    var calm = sel.some(function (n) { return ['เศร้า', 'โกรธ', 'กลัว', 'กังวล'].indexOf(n) >= 0; });
    actDone('act-checkin', $('#ciOut'), 'ขอบคุณที่บอกครูนะ วันนี้หนูรู้สึก <b>' + sel.join(' · ') + '</b>' +
      (calm ? '<br>💗 ถ้ายังไม่สบายใจ เดี๋ยวเราจะฝึกวิธีสงบใจกัน และหนูมาเล่าให้ครูฟังได้เสมอ' : '<br>🌟 ขอให้เป็นวันที่ดีนะ'));
  };
  /* 2.2 ร่างกาย */
  Array.prototype.forEach.call(document.querySelectorAll('.hs'), function (g) {
    function show() {
      Array.prototype.forEach.call(document.querySelectorAll('.hs'), function (x) { x.classList.remove('on'); }); g.classList.add('on');
      var d = BODY[g.getAttribute('data-p')]; Kit.sound.tap();
      $('#bodyOut').innerHTML = '<span style="font-size:2.2rem">' + d[2] + '</span> <b>' + d[0] + '</b><br>' + d[1];
    }
    g.addEventListener('click', show); g.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') show(); });
  });
  /* ทายอารมณ์จากท่าทาง */
  var mOut = $('#mimeOut');
  $('#mimeBtn').onclick = function () { var e = EMO[Math.floor(Math.random() * EMO.length)]; Kit.sound.tap(); mOut.innerHTML = e[0] + ' ' + e[1]; };
  $('#mimeHide').onclick = function () { mOut.innerHTML = '❓'; };
  /* หายใจลูกโป่ง 3 รอบ */
  var bt = [], ball = $('#ball'), bc = $('#bCnt');
  function clearB() { bt.forEach(clearTimeout); bt = []; }
  $('#bStart').onclick = function () {
    clearB(); var t = 0, sl = ball.closest('.slide');
    function at(ms, f) { bt.push(setTimeout(function () { if (!sl.classList.contains('on')) { clearB(); return; } f(); }, ms)); }
    for (var r = 0; r < 3; r++) {
      (function (r) {
        at(t, function () { ball.classList.add('in'); ball.textContent = 'หายใจเข้า… 🌬️'; });
        for (var k = 1; k <= 4; k++) (function (k) { at(t + (k - 1) * 1000, function () { bc.textContent = k; }); })(k);
        t += 4000;
        at(t, function () { ball.classList.remove('in'); ball.textContent = 'หายใจออก… 😮‍💨'; });
        for (var j = 1; j <= 4; j++) (function (j) { at(t + (j - 1) * 1000, function () { bc.textContent = j; }); })(j);
        t += 4000;
        at(t, function () { bc.textContent = 'รอบที่ ' + (r + 1) + ' ✓'; });
        t += 800;
      })(r);
    }
    at(t, function () { ball.textContent = 'ใจสงบแล้ว 😌'; bc.textContent = ''; actDone('act-breath', $('#bDone'), 'เก่งมาก ใช้วิธีนี้ได้ทุกครั้งที่ใจร้อนหรือตื่นเต้นนะ'); });
  };
  /* นับ 1–10 */
  var nt = [];
  $('#nStart').onclick = function () {
    nt.forEach(clearTimeout); nt = []; var el = $('#nCnt'), sl = el.closest('.slide');
    for (var i = 1; i <= 10; i++) (function (i) {
      nt.push(setTimeout(function () { if (!sl.classList.contains('on')) return; el.textContent = i; Kit.sound.tap(); }, (i - 1) * 1300));
    })(i);
    nt.push(setTimeout(function () { if (!sl.classList.contains('on')) return; el.textContent = '😌'; actDone('act-count', $('#nDone'), 'ใจเย็นลงไหม? ถ้ายังไม่หาย นับซ้ำอีกรอบได้นะ'); }, 13300));
  };
  /* มือแห่งความไว้ใจ (เก็บในเครื่อง) */
  var KEY = 'kruau-gd4-trust';
  try { var sv = JSON.parse(localStorage.getItem(KEY) || '[]'); sv.forEach(function (v, i) { var x = $('#tr' + (i + 1)); if (x) x.value = v; }); } catch (e) {}
  $('#trDone').onclick = function () {
    var v = [1, 2, 3, 4, 5].map(function (i) { return $('#tr' + i).value.trim(); }), n = v.filter(Boolean).length;
    try { localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) {}
    if (n < 1) { $('#trOut').innerHTML = '✍️ ลองเขียนอย่างน้อย 1 คนก่อนนะ'; return; }
    actDone('act-trust', $('#trOut'), 'หนูมีผู้ใหญ่ที่ไว้ใจได้ <b>' + n + ' คน</b> จำไว้นะ ไม่ต้องแบกเรื่องหนักใจคนเดียว 💗');
  };
};
'''


# =================================================================== หน้ารวม
def build_hub():
    src = open(HUBSRC + '/index.html', encoding='utf-8').read()
    head = src[:src.index('<body>')]
    head = re.sub(r':root\{--main:[^}]*\}', MAIN, head, count=1)
    head = re.sub(r'<title>[^<]*</title>', '<title>แนะแนว ป.4 สไตล์ครูอู๋</title>', head)
    head = head.replace('.hero{background:linear-gradient(120deg,#FF7A45,#9B6CF0);', '.hero{background:linear-gradient(120deg,#22A699,#3FA9F5);').replace('box-shadow:0 6px 0 #7343D6', 'box-shadow:0 6px 0 #15786F')
    head = head.replace('</style>', '''.lc h3{font-size:clamp(1.25rem,2.6vw,1.45rem)}
.lc .le{font-size:2.8rem}
.lc ul{margin:0;padding-left:1.1em;color:var(--ink-soft);font-size:clamp(1rem,2.2vw,1.08rem);line-height:1.55;flex:1}
.lc .st{font-size:1.05rem}
.lc.soon{opacity:.62;box-shadow:0 5px 0 #ddd;border-style:dashed;cursor:default}
.lc.soon .st{color:#999}
.lc:not(.soon):hover{transform:translateY(-2px)}
#prog{display:inline-block;background:rgba(255,255,255,.22);border-radius:999px;padding:4px 14px;font-weight:700;margin-top:8px}
.hero p{font-size:clamp(1.05rem,2.6vw,1.25rem)}
</style>''', 1)
    cards = ''
    for n, folder, icon, color, title, subs in CHAPTERS:
        body = f'<span class="le">{icon}</span><span class="tag">บทที่ {n}</span><h3>{title}</h3><ul>' + ''.join(f'<li>{s}</li>' for s in subs) + '</ul>'
        if folder:
            cards += f'<a class="lc" href="../{folder}/" data-id="{folder}" style="--c:{color}">{body}<span class="st">ยังไม่ได้เรียน</span></a>'
        else:
            cards += f'<div class="lc soon" style="--c:{color}" aria-disabled="true">{body}<span class="st">🔜 เร็ว ๆ นี้</span></div>'
    total = 3 * len(CHAPTERS)
    html = head + f'''<body>
<div class="wrap">
  <section class="hero"><div class="t"><h1>แนะแนว ป.4 สไตล์ครูอู๋</h1><p>รู้จักตัวเอง ดูแลใจ อยู่กับเพื่อนอย่างมีความสุข และก้าวไปหาฝันทีละก้าว 🌱</p><p id="prog">⭐ สะสมดาวแล้ว 0 / {total} ดวง</p></div><img src="k5.webp" alt="ครูอู๋"></section>
  <div class="cards">{cards}</div>
  <p class="credit">สื่อการสอนโดย ครูอู๋ ธนศักดิ์ แก้วถาวร · KruAu ห้องเรียนแสนสนุก · ใช้บน iPad โน้ตบุ๊ก และจอใหญ่หน้าชั้นได้</p>
</div>
<script>
(function () {{
  var got = 0;
  Array.prototype.forEach.call(document.querySelectorAll('a.lc'), function (a) {{
    try {{ var r = JSON.parse(localStorage.getItem('{PREFIX}' + a.getAttribute('data-id')) || 'null');
      if (r) {{ got += r.s; a.classList.add('done'); a.querySelector('.st').textContent = '⭐'.repeat(r.s) + '☆'.repeat(3 - r.s) + ' ได้ ' + r.g + '/' + r.n; }} }} catch (e) {{}}
  }});
  document.getElementById('prog').textContent = '⭐ สะสมดาวแล้ว ' + got + ' / {total} ดวง';
}})();
</script>
</body>
</html>
'''
    d = MEDIA + '/gd4-hub'
    os.makedirs(d, exist_ok=True)
    shutil.copy(HUBSRC + '/kit.css', d + '/kit.css')
    shutil.copy(HUBSRC + '/k5.webp', d + '/k5.webp')
    open(d + '/index.html', 'w', encoding='utf-8').write(html)
    print('built gd4-hub')


if __name__ == '__main__':
    import gd_chapters
    gd_chapters.build_all()
    build_ch2()
    build_hub()
