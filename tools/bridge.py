#!/usr/bin/env python3
"""ธนาคารแต้ม KruAu: ใส่ tools/kruau-bridge.js ให้เกม เพื่อส่งผล (ด่าน ดาว) ให้เว็บ KruAu ที่เปิดเกมไว้ในกรอบ

1) เกมชุด kit (games/*/kit.js ที่มี K.mount): ต่อท้าย kit.js — ตอนหน้าสรุปผลเปิด จะส่งผลเอง และแสดงกล่อง 🪙
   ถ้ามี bridge รุ่นเก่าอยู่แล้ว (ตั้งแต่บรรทัด "/* ---------- KruAu bridge" ถึงท้ายไฟล์) จะแทนด้วยรุ่นปัจจุบัน
2) เกมนอกชุด kit (ตาราง NONKIT ด้านล่าง): คัดลอก kruau-bridge.js ไปไว้ในโฟลเดอร์เกม + แทรก <script> ใน index.html
   + แทรกบรรทัด KRUAU_BRIDGE.report({level, stars, acc, sig}) ตรงจุดจบรอบของเกม (หาจากข้อความ anchor ในไฟล์)
   ถ้าเกมถูกแก้บน claude.ai จน anchor หาไม่เจอ สคริปต์จะเตือน ⚠️ — ต้องหาจุดจบรอบใหม่แล้วแก้ตาราง

- บันทึก sha256 (8 ตัวแรก) ของไฟล์ต้นฉบับไว้ใน games.json ช่อง "upstream" ตอนซิงก์จึงเทียบกับต้นฉบับบน claude.ai ได้ถูก
- รันซ้ำได้ (ไฟล์ที่ใส่แล้ว จะไม่ถูกแตะซ้ำ)

3) เกมนอกโฟลเดอร์ games/ (ตาราง EXTRA): lib/kit.js (kit กลางของเกมขยับร่างกาย p4-bubbles-cam, p5-runner-tilt) และ media/m3-times-game
4) เขียนแผนที่ "points" ใน games.json: { "games/<โฟลเดอร์>/": 1|0, "p4-bubbles-cam/": 1, "media/<โฟลเดอร์>/": 0 ... }
   1 = เกมนี้ส่งแต้มให้ KruAu ได้ — หลังบ้าน KruAu ใช้แสดง 🪙 ส่งแต้มได้ / ⚪ ไม่ส่งแต้ม ทุกเกม

ใช้: python3 tools/bridge.py            (ทุกเกม)
     python3 tools/bridge.py f4-        (เฉพาะโฟลเดอร์ที่ขึ้นต้นด้วย)
"""
import hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = '/* ---------- KruAu bridge'
TAG = '<script src="kruau-bridge.js"></script>'
SHIM_TAG = '<script src="kruau-shim.js"></script>'

# ดาวตามร้อยละ: KRUAU_BRIDGE.stars(p) = 3 (>=90) / 2 (>=70) / 1 • sig ต้องไม่ซ้ำกันในแต่ละรอบ
R = 'try { KRUAU_BRIDGE.report(%s); } catch (e) {}'
# โฟลเดอร์เกมนอก games/ ที่ใส่ bridge ด้วย (path จากรากของ repo)
EXTRA = ['lib', 'media/m3-times-game']
NONKIT = [
    ('m3-times-game', 'index.html', "      var st = p.score >= ST.t / 2 ? 3 : p.score >= ST.t / 4 ? 2 : p.score > 0 ? 1 : 0;\n", 'after',
     '      if (st) ' + R % '{level: 1, stars: st, acc: acc, sig: "times:" + Date.now()}' + '\n'),
    # (โฟลเดอร์ หรือ คำขึ้นต้น + '*', ไฟล์, anchor, 'after'|'before', โค้ดที่แทรก)
    ('hu-*', 'headsup.js', '  $("#app").className = "result";\n', 'after',
     '  ' + R % '{level: 1, stars: G.got.length >= 8 ? 3 : G.got.length >= 5 ? 2 : 1, acc: null, sig: C.key + ":" + Date.now()}' + '\n'),
    ('pose-*', 'pose.js', 'pct = G.log.length ? Math.round(100 * ok / G.log.length) : 0;\n', 'after',
     '  ' + R % '{level: 1, stars: KRUAU_BRIDGE.stars(pct), acc: pct, sig: "pose:" + Date.now()}' + '\n'),
    ('m5-pose', 'game.js', '  const pct = G.log.length ? Math.round(100 * ok / G.log.length) : 0;\n', 'after',
     '  ' + R % '{level: G.level || 1, stars: KRUAU_BRIDGE.stars(pct), acc: pct, sig: "m5-pose:" + Date.now()}' + '\n'),
    ('sudoku-race', 'app.js', '  LS.set("stats", stats);\n', 'after',
     '  { const p = Math.max(0, 100 - 10 * (st.hints || 0)); ' + R % '{level: {easy: 1, exam: 2, hard: 3}[st.p.level] || 1, stars: KRUAU_BRIDGE.stars(p), acc: p, sig: "sudoku:" + Date.now()}' + ' }\n'),
    ('sudoku-race', 'app.js', '  ex.done = true; ex.result = { res, errs, pts, correct, score, bonus, total: score + bonus, used, left, auto };\n', 'after',
     '  ' + R % '{level: {easy: 1, exam: 2, hard: 3}[ex.level] || 1, stars: KRUAU_BRIDGE.stars(correct * 10), acc: correct * 10, sig: "sudoku-exam:" + ex.start}' + '\n'),
    ('quick-calc-race', 'kl.js', '  app.innerHTML = `<section class="card resx">', 'before',
     '  if (L.length) { const p = Math.round(100 * be / L.length); ' + R % '{level: prefs.lv === 2 ? 2 : 1, stars: KRUAU_BRIDGE.stars(p), acc: p, sig: "qcr:" + Date.now()}' + ' }\n'),
    ('math-genius', 'app.js', 'hist.unshift({ at: Date.now(), lv: E.lv, p, total, used }); LS.set("hist", hist.slice(0, 30));\n', 'after',
     '  ' + R % '{level: E.lv === 2 ? 2 : 1, stars: KRUAU_BRIDGE.stars(total), acc: total, sig: "mg:" + E.start}' + '\n'),
    ('amath-trainer', 'trainer.js', '  if (pct > stats.bestTimed) { stats.bestTimed = pct; saveStats(); }\n', 'after',
     '  ' + R % '{level: 1, stars: KRUAU_BRIDGE.stars(pct), acc: pct, sig: "amt:" + Date.now()}' + '\n'),
    ('amath-board', 'board.js', '  save(); stopLoop(); renderAll(); result();\n', 'before',
     '  if (S.cfg.ai) ' + R % '{level: S.cfg.level || 1, stars: S.score[0] === S.score[1] ? 2 : S.score[0] > S.score[1] ? 3 : 1, acc: null, sig: "amb:" + Date.now()}' + '\n'),
    ('pizza-twins', 'index.html', '  const stars = G.mistakes <= Math.floor(G.pairs/2) ? 3 : G.mistakes <= G.pairs ? 2 : 1;\n', 'after',
     '  { const p = Math.round(100 * G.pairs / (G.pairs + G.mistakes)); ' + R % '{level: G.level, stars: KRUAU_BRIDGE.stars(p), acc: p, sig: "pizza:" + Date.now()}' + ' }\n'),
]


def note_upstream(g, name, raw, text):
    """ไฟล์ยังไม่ถูกเราแก้: ถ้าไม่เคยถูก relink/shim แก้ (ไม่มี ../โฟลเดอร์/ หรือ kruau-shim) ไฟล์นี้คือต้นฉบับ → บันทึก sha เลย
    ถ้าเคยถูก relink แก้ → relink บันทึก sha ต้นฉบับไว้แล้ว เก็บค่าเดิม"""
    if g is None:
        return
    up = g.setdefault('upstream', {})
    if SHIM_TAG in text or re.search(r'["\'(]\.\./[\w-]+/', text):
        up.setdefault(name, hashlib.sha256(raw).hexdigest()[:8])
    else:
        up[name] = hashlib.sha256(raw).hexdigest()[:8]


def has_bridge(d):
    for n in os.listdir(d):
        if n.endswith(('.js', '.html')):
            t = open(os.path.join(d, n), encoding='utf-8', errors='ignore').read()
            if 'KRUAU_BRIDGE' in t:
                return True
            if n == 'index.html' and '../lib/kit.js' in t and 'KRUAU_BRIDGE' in open(os.path.join(ROOT, 'lib', 'kit.js'), encoding='utf-8').read():
                return True
    return False


def points_map():
    """ทุกโฟลเดอร์ที่เปิดเป็นหน้าได้ (มี index.html): games/*, media/*, และโฟลเดอร์ระดับบน (เช่น p4-bubbles-cam) → 1/0"""
    out = {}
    for base in ('games', 'media', ''):
        root = os.path.join(ROOT, base)
        for f in sorted(os.listdir(root)):
            d = os.path.join(root, f)
            if base == '' and f in ('games', 'media', 'lib', 'tools') or f.startswith('.'):
                continue
            if os.path.isfile(os.path.join(d, 'index.html')):
                out[(base + '/' if base else '') + f + '/'] = 1 if has_bridge(d) else 0
    return out


def match(pat, folder):
    return folder.startswith(pat[:-1]) if pat.endswith('*') else folder == pat


def main(prefix=''):
    bridge = open(os.path.join(ROOT, 'tools', 'kruau-bridge.js'), encoding='utf-8').read()
    path = os.path.join(ROOT, 'games.json')
    book = json.load(open(path, encoding='utf-8'))
    by_folder = {v['folder']: v for v in book['games'].values()}
    changed, skipped, nonkit, warn = [], [], [], []
    dirs = [('games/' + f, f) for f in sorted(os.listdir(os.path.join(ROOT, 'games')))] + [(e, os.path.basename(e)) for e in EXTRA]
    for rel, folder in dirs:
        gdir = os.path.join(ROOT, rel)
        if not folder.startswith(prefix) or not os.path.isdir(gdir):
            continue
        g = by_folder.get(folder)
        # ----- 1) kit.js -----
        fp = os.path.join(gdir, 'kit.js')
        if os.path.isfile(fp):
            raw = open(fp, 'rb').read()
            text = raw.decode('utf-8')
            if 'K.mount' in text and not ('KRUAU_BRIDGE' in text and MARK not in text):
                base = text[:text.index(MARK)] if MARK in text else text
                new = base.rstrip('\n') + '\n\n' + bridge
                if new != text:
                    if MARK not in text:
                        note_upstream(g, 'kit.js', raw, text)
                    if g is None and rel.startswith('games/'):
                        skipped.append(folder)
                    open(fp, 'w', encoding='utf-8', newline='').write(new)
                    changed.append(folder)
            continue
        # ----- 2) เกมนอกชุด kit -----
        rules = [r for r in NONKIT if match(r[0], folder)]
        if not rules:
            continue
        did = []
        bp = os.path.join(gdir, 'kruau-bridge.js')
        if not os.path.isfile(bp) or open(bp, encoding='utf-8').read() != bridge:
            open(bp, 'w', encoding='utf-8', newline='').write(bridge)
            did.append('kruau-bridge.js')
        files = {}
        for name in ['index.html'] + [r[1] for r in rules]:
            if name not in files:
                raw = open(os.path.join(gdir, name), 'rb').read()
                files[name] = [raw, raw.decode('utf-8')]
        html = files['index.html'][1]
        if TAG not in html:
            i = html.find('<script')
            if i < 0:
                warn.append('%s/index.html ไม่มี <script>' % folder)
            else:
                files['index.html'][1] = html[:i] + TAG + html[i:]
        by_file = {}
        for r in rules:
            by_file.setdefault(r[1], []).append(r)
        for name, rs in by_file.items():
            text = files[name][1]
            if 'KRUAU_BRIDGE.report' in text:
                continue
            for _, _, anchor, where, code in rs:
                if text.count(anchor) != 1:
                    warn.append('%s/%s: หาจุดจบรอบไม่เจอ (anchor %d ที่) — เกมอาจถูกแก้บน claude.ai ต้องแก้ตาราง NONKIT' % (folder, name, text.count(anchor)))
                    break
                text = text.replace(anchor, anchor + code if where == 'after' else code + anchor)
            else:
                files[name][1] = text
        for name, (raw, text) in files.items():
            old = raw.decode('utf-8')
            if text != old:
                note_upstream(g, name, raw, old)
                open(os.path.join(gdir, name), 'w', encoding='utf-8', newline='').write(text)
                did.append(name)
        if did:
            nonkit.append('%s (%s)' % (folder, ', '.join(did)))
    pts = points_map()
    if changed or nonkit or book.get('points') != pts:
        book['points'] = pts
        open(path, 'w', encoding='utf-8').write(json.dumps(book, ensure_ascii=False, indent=1) + '\n')
    print('แผนที่ points: ส่งแต้มได้ %d / ไม่ส่ง %d โฟลเดอร์ (ไม่ส่ง: %s)' % (sum(pts.values()), len(pts) - sum(pts.values()),
          ', '.join(k for k, v in pts.items() if not v and not k.startswith('media/')) or '-'))
    print('ใส่ bridge ใน kit.js แล้ว %d เกม' % len(changed) + (': ' + ', '.join(changed) if 0 < len(changed) <= 10 else ''))
    print('เกมนอกชุด kit แก้ %d เกม' % len(nonkit) + (':\n  ' + '\n  '.join(nonkit) if nonkit else ''))
    if skipped:
        print('⚠️ ไม่พบใน games.json (ไม่ได้บันทึก upstream):', ', '.join(skipped))
    for w in warn:
        print('⚠️', w)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '')
