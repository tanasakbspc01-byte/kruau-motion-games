#!/usr/bin/env python3
"""หน้าตาเกมแบบใหม่ (KruAu shell): แถบบนแถบเดียว • หน้าเริ่มเกมไม่ต้องเลื่อน • จำชื่อข้ามเกม • พื้นที่เกมพอดีจอ • ปุ่มเต็มจอ

ใส่ให้เกมโดยไม่แก้ kit.js (bridge.py เขียนทับท้าย kit.js ได้ตลอด และเกมซิงก์จาก claude.ai ก็ทับ kit ได้):
- คัดลอก tools/kruau-shell.js และ tools/kruau-shell.css ไปในโฟลเดอร์เกม
  (ถ้ามี tools/shell-extra/<โฟลเดอร์>.css จะต่อท้าย kruau-shell.css ของเกมนั้น เช่น ซูโดกุที่จัดหน้าเอง)
- index.html: แทรก <link rel="stylesheet" href="kruau-shell.css"> ก่อน </head>
  และ <script src="kruau-shell.js"></script> ต่อจาก <script src="kit.js"> (เกมนอกชุด kit: ก่อน </body>)
- บันทึก sha ต้นฉบับของ index.html ใน games.json ช่อง upstream (เหมือน bridge.py)

- เกมที่ใช้ตำแหน่งเมาส์/นิ้ว (ลาก เล็ง วาด) ได้ data-nozoom: ไม่ขยายด้วย zoom (ตำแหน่งที่กดจะเพี้ยน) แต่ได้หน้าตาใหม่อย่างอื่นครบ

ใช้: python3 tools/shell.py --kit            (ใส่ให้เกมชุด kit ทุกเกม + อัปเดตเกมที่ใส่แล้ว)
     python3 tools/shell.py f-stroop fm-dots   (ใส่ให้เกมที่ระบุ)
     python3 tools/shell.py                    (อัปเดตไฟล์ shell ในเกมที่ใส่ไว้แล้วเป็นรุ่นปัจจุบัน)
"""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridge import note_upstream  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, 'tools')
LINK = '<link rel="stylesheet" href="kruau-shell.css">'
TAG = '<script src="kruau-shell.js"></script>'
TAG_NOZOOM = '<script src="kruau-shell.js" data-nozoom></script>'
TAG_RE = re.compile(r'<script src="kruau-shell\.js"[^>]*></script>')
KIT_TAG = '<script src="kit.js"></script>'
# เกมที่ใช้ตำแหน่งเมาส์/นิ้ว (ลาก เล็ง วาด): ห้ามขยายด้วย zoom เพราะตำแหน่งที่กดจะเพี้ยน → ใส่ data-nozoom
POINTER = re.compile(r'getBoundingClientRect|elementFromPoint|clientX|clientY|offsetX|pageX|pointermove|mousemove|touchmove')


def uses_pointer(gdir):
    for n in os.listdir(gdir):
        if n.endswith(('.js', '.html')) and n != 'kit.js' and not n.startswith('kruau-'):
            if POINTER.search(read(os.path.join(gdir, n))):
                return True
    return False


def read(p):
    return open(p, encoding='utf-8').read()


def write_if(p, text):
    if os.path.isfile(p) and read(p) == text:
        return False
    open(p, 'w', encoding='utf-8', newline='').write(text)
    return True


def main(folders):
    js = read(os.path.join(TOOLS, 'kruau-shell.js'))
    css = read(os.path.join(TOOLS, 'kruau-shell.css'))
    path = os.path.join(ROOT, 'games.json')
    book = json.load(open(path, encoding='utf-8'))
    by_folder = {v['folder']: v for v in book['games'].values()}
    gdirs = os.path.join(ROOT, 'games')
    kit = '--kit' in folders
    folders = [f for f in folders if f != '--kit']
    if kit:
        folders += [f for f in sorted(os.listdir(gdirs)) if f not in folders and os.path.isfile(os.path.join(gdirs, f, 'kit.js'))
                    and 'K.mount' in read(os.path.join(gdirs, f, 'kit.js'))]
    if not folders or kit:
        folders += [f for f in sorted(os.listdir(gdirs)) if f not in folders
                    and os.path.isfile(os.path.join(gdirs, f, 'index.html')) and TAG_RE.search(read(os.path.join(gdirs, f, 'index.html')))]
    done, warn, book_changed = [], [], False
    for folder in folders:
        gdir = os.path.join(gdirs, folder)
        ip = os.path.join(gdir, 'index.html')
        if not os.path.isfile(ip):
            warn.append('%s: ไม่มี index.html' % folder)
            continue
        did = []
        extra = os.path.join(TOOLS, 'shell-extra', folder + '.css')
        if write_if(os.path.join(gdir, 'kruau-shell.js'), js):
            did.append('kruau-shell.js')
        if write_if(os.path.join(gdir, 'kruau-shell.css'), css + (read(extra) if os.path.isfile(extra) else '')):
            did.append('kruau-shell.css')
        raw = open(ip, 'rb').read()
        html = raw.decode('utf-8')
        new = html
        if LINK not in new:
            i = new.find('</head>')
            if i < 0:
                warn.append('%s/index.html ไม่มี </head>' % folder)
                continue
            new = new[:i] + LINK + '\n' + new[i:]
        tag = TAG_NOZOOM if uses_pointer(gdir) else TAG
        if TAG_RE.search(new) and tag not in new:
            new = TAG_RE.sub(tag, new, 1)
        if tag not in new:
            if KIT_TAG in new:
                new = new.replace(KIT_TAG, KIT_TAG + '\n' + tag, 1)
            else:
                i = new.rfind('</body>')
                if i < 0:
                    warn.append('%s/index.html ไม่มี </body>' % folder)
                    continue
                new = new[:i] + tag + new[i:]
        if new != html:
            g = by_folder.get(folder)
            before = json.dumps(g, sort_keys=True) if g else ''
            note_upstream(g, 'index.html', raw, html)
            book_changed = book_changed or (g is not None and json.dumps(g, sort_keys=True) != before)
            open(ip, 'w', encoding='utf-8', newline='').write(new)
            did.append('index.html')
        if did:
            done.append('%s (%s)' % (folder, ', '.join(did)))
    if book_changed:
        open(path, 'w', encoding='utf-8').write(json.dumps(book, ensure_ascii=False, indent=1) + '\n')
    print('ใส่/อัปเดต shell %d เกม' % len(done) + (':\n  ' + '\n  '.join(done) if done else ''))
    for w in warn:
        print('⚠️', w)


if __name__ == '__main__':
    main(sys.argv[1:])
