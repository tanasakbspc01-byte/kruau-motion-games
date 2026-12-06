#!/usr/bin/env python3
"""ต่อท้าย tools/kruau-bridge.js เข้า games/*/kit.js (ธนาคารแต้ม KruAu)
เมื่อหน้าสรุปผลของเกมชุด kit เปิด เกมจะส่งผล (ด่าน ดาว) ให้เว็บ KruAu ที่เปิดเกมไว้ในกรอบ แล้วแสดงกล่อง 🪙 แต้มที่ได้

- แก้เฉพาะ kit.js ที่มี K.mount; ถ้ามี bridge รุ่นเก่าอยู่แล้ว (ตั้งแต่บรรทัด "/* ---------- KruAu bridge" ถึงท้ายไฟล์) จะแทนด้วยรุ่นปัจจุบัน
- บันทึก sha256 (8 ตัวแรก) ของไฟล์ต้นฉบับไว้ใน games.json ช่อง "upstream" (ถ้า relink ยังไม่ได้บันทึกไว้)
  ตอนซิงก์จึงเทียบกับต้นฉบับบน claude.ai ได้ถูก ไม่นับว่าเกมเปลี่ยน
- รันซ้ำได้ (ไฟล์ที่มี bridge รุ่นเดียวกันแล้ว จะไม่ถูกแตะซ้ำ)

ใช้: python3 tools/bridge.py            (ทุกเกม)
     python3 tools/bridge.py f4-        (เฉพาะโฟลเดอร์ที่ขึ้นต้นด้วย)
"""
import hashlib, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = '/* ---------- KruAu bridge'


def main(prefix=''):
    bridge = open(os.path.join(ROOT, 'tools', 'kruau-bridge.js'), encoding='utf-8').read()
    path = os.path.join(ROOT, 'games.json')
    book = json.load(open(path, encoding='utf-8'))
    by_folder = {v['folder']: v for v in book['games'].values()}
    changed, skipped = [], []
    for folder in sorted(os.listdir(os.path.join(ROOT, 'games'))):
        fp = os.path.join(ROOT, 'games', folder, 'kit.js')
        if not folder.startswith(prefix) or not os.path.isfile(fp):
            continue
        raw = open(fp, 'rb').read()
        text = raw.decode('utf-8')
        if 'K.mount' not in text:
            continue
        if MARK in text:
            base = text[:text.index(MARK)]
        elif 'KRUAU_BRIDGE' in text:
            continue
        else:
            base = text
        new = base.rstrip('\n') + '\n\n' + bridge
        if new == text:
            continue
        g = by_folder.get(folder)
        if g is not None and MARK not in text:
            g.setdefault('upstream', {}).setdefault('kit.js', hashlib.sha256(raw).hexdigest()[:8])
        elif g is None:
            skipped.append(folder)
        open(fp, 'w', encoding='utf-8', newline='').write(new)
        changed.append(folder)
    if changed:
        open(path, 'w', encoding='utf-8').write(json.dumps(book, ensure_ascii=False, indent=1) + '\n')
    print('ใส่ bridge แล้ว %d เกม' % len(changed) + (': ' + ', '.join(changed) if 0 < len(changed) <= 10 else ''))
    if skipped:
        print('⚠️ ไม่พบใน games.json (ไม่ได้บันทึก upstream):', ', '.join(skipped))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '')
