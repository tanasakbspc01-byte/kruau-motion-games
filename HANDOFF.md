# HANDOFF — ส่งต่องาน KruAu ไปแชตใหม่

อัปเดตล่าสุด: 22 ธ.ค. 2026 • ไฟล์นี้มีเหมือนกันทั้ง 2 repo (`game-kruau` และ `kruau-motion-games`)

## 1. เป้าหมายของโปรเจกต์
**KruAu** คือเว็บห้องเรียนของครู สำหรับนักเรียน ป.1–6 รวมเกม สื่อการสอน แบบทดสอบ และธนาคารแต้ม
งานแบ่งเป็น 2 repo:

| repo | คืออะไร | ขึ้นเว็บอย่างไร |
|---|---|---|
| `tanasakbspc01-byte/game-kruau` (GitHub แจ้งว่าย้ายไป `game-Kruau` ใช้ได้เหมือนกัน) | เว็บหลัก Google Apps Script (.gs + .html) | **ผู้ใช้คัดลอกไฟล์ไปวางใน Apps Script เอง** แล้ว Deploy เวอร์ชันใหม่ |
| `tanasakbspc01-byte/kruau-motion-games` | เกมและสื่อการสอน (HTML ล้วน) | GitHub Pages อัตโนมัติ 1–3 นาทีหลัง push `main` |

เกมสร้างบน claude.ai เป็น artifact แล้ว "ย้าย" มา repo เกม เพราะ claude.ai เปิดซ้อนในเว็บอื่นไม่ได้
เว็บ KruAu อ่าน `games.json` เพื่อเปลี่ยนลิงก์ claude.ai เป็นลิงก์เกมใน repo อัตโนมัติ

## 2. กติกาที่ต้องอ่านก่อนเริ่ม
- `game-kruau/.claude/CLAUDE.md` — ทุกครั้งที่แก้เว็บหลัก: เพิ่มเวอร์ชัน, ป้ายเวอร์ชันในทุกไฟล์ที่แก้, `EXPECTED_FILES`, คู่มือ `อัปเดต-<ver>-<ชื่อ>.md`, ทดสอบ, push
- `kruau-motion-games/.claude/CLAUDE.md` — ขั้นตอน "อัปเดตเกม" (ข้อ 1–8) และสื่อการสอน `media/`
- ตอบผู้ใช้เป็นภาษาไทย สั้น ชัด มีตารางไฟล์ที่ต้องวาง
- นโยบายเลขเวอร์ชัน: แก้บั๊ก → x.y.1 • ฟีเจอร์ใหม่ → x.(y+1).0 • **3.0.0 เก็บไว้สำหรับการเปลี่ยนครั้งใหญ่จริง ๆ**
- งานเล็กแก้ตรง `main` ได้ • งานเปลี่ยนหน้าตาใหญ่ทำใน branch ใหม่ ส่งภาพก่อน/หลัง และ **ห้าม merge/deploy จนผู้ใช้อนุมัติ**
- ห้ามแก้ชีตของผู้ใช้ (Google Sheet id `1hWyIK-_z5f8mTiIdC3Ch0Elsw5Zr5DwuBKKs6GweGBs`) — อ่านได้อย่างเดียว
- ห้ามใส่ไฟล์ทดสอบใน repo (ผู้ใช้ไม่อยากเห็น) • ห้ามใส่ชื่อรุ่นโมเดลใน commit
- proxy ของ session ลบ branch บน GitHub ไม่ได้ → บอกผู้ใช้ให้ลบเองบนเว็บ GitHub

## 3. ไฟล์สำคัญ

### game-kruau (เว็บหลัก)
| ไฟล์ | หน้าที่ |
|---|---|
| `Index.html` | หน้าเว็บ + ตัวโหลด `include()` ไฟล์ js_*/css (เปิดในแอปจะขึ้น error เพราะ `include` ทำงานได้เฉพาะบน Apps Script — ไม่ใช่บั๊ก) |
| `js_Core.html` | `APP_VERSION` (ตอนนี้ 2.24.0), `KRUAU_VER`, `EXPECTED_FILES`, ฟังก์ชันกลาง |
| `js_Home.html` | หน้าแรก, ตัวเปิดเกม `showFrame` / `frameWait` (แถบเหลือง 8 วินาที) |
| `js_Points.html` / `10_Points.gs` | ธนาคารแต้ม (รับ `kruau:report` จากเกม, ตอบ `kruau:student` ชื่อนักเรียน) |
| `js_Admin.html` / `4_Admin.gs` | หลังบ้านครู |
| `11_Closet.gs` | ห้องแต่งตัว • `12_Missions.gs` ภารกิจ • `1_Main.gs` setup + HEADERS ชีต |
| `คู่มืออัปเดต.md` | ตารางประวัติเวอร์ชัน • `อัปเดต-*.md` คู่มือรายรอบ |

### kruau-motion-games (เกม)
| ไฟล์ | หน้าที่ |
|---|---|
| `games.json` | สมุดรายชื่อเกม `<รหัส artifact>: {folder, title, upstream}` + แผนที่ `points` |
| `games/<โฟลเดอร์>/` | 286 เกม (kit 268 เกม: index.html + kit.js + kit.css ของตัวเอง) |
| `tools/relink.py` | เปลี่ยนลิงก์ claude.ai ในเกมเป็น `../<โฟลเดอร์>/` + บันทึก sha ต้นฉบับ |
| `tools/bridge.py` + `kruau-bridge.js` | ต่อธนาคารแต้มเข้า kit.js (ตาราง `NONKIT`, `EXTRA` สำหรับเกมนอกชุด) |
| `tools/shell.py` + `kruau-shell.js/.css` | **หน้าตาเกมใหม่** (แถบบนแถบเดียว, จำชื่อข้ามเกม + "ไม่ใช่ฉัน", แท็บวิธีเล่น/คะแนน, ปุ่มเต็มจอ, หน้าเล่นพอดีจอ) • `tools/shell-extra/<โฟลเดอร์>.css` CSS เฉพาะเกม |
| `แม่แบบเกม-claude-ai.md` | กติกาให้ผู้ใช้วางในคำสั่งโปรเจกต์ claude.ai เพื่อสร้างเกมใหม่ให้เข้ากับหน้าตาใหม่ |
| `media/` | สื่อการสอน (ไม่ผ่าน games.json) • `lib/kit.js` kit ของ `p4-bubbles-cam`, `p5-runner-tilt` |

### นอก repo (สำคัญ — ดูข้อ 6)
- `/home/user/KruAu_dev/` — เครื่องมือทดสอบ: `build.py` (ประกอบเว็บ + ตรวจกติกา Apps Script), `gas_mock.js`, ชุดทดสอบ `test*.js`, `audit_shell.js` (ตรวจหน้าตาใหม่ทุกเกม), `fit_some.js`, `shell_frame.html` (จำลองกรอบ KruAu)
- `/home/claude/ac/` (`kitpage.py`, `build_ac.py`, `build_hs.py`, `build_wk.py`, `build_ar.py`) และ `/home/claude/ws/` — ตัวสร้างสื่อการสอน (อ้างใน CLAUDE.md ของ repo เกม)

## 4. สิ่งที่เสร็จแล้ว (ล่าสุด)
- **KruAu 2.24.0** (merge เข้า `main` แล้ว): ไฟล์ที่เปลี่ยน `js_Core`, `js_Home` — เปิดเกมจาก repo แล้วไม่แสดงแถบเหลือง โผล่เฉพาะถ้าเกมไม่ส่ง `kruau:hello` ใน 8 วินาที • คู่มือ `อัปเดต-2.24.0-แถบเกมแถบเดียว.md`
- **หน้าตาเกมใหม่** (merge เข้า `main` แล้ว): เกม kit ทุกเกม + ปุ่มเต็มจอเกมนอกชุด 16 เกม • ผลตรวจที่ 1366 ในกรอบ: ปุ่มด่านหลุดจอ 111 → 0 เกม, หน้าเล่นต้องเลื่อน 243 → 106 เกม; ที่ 1920: 62 → 5 เกม
  - เกมที่ใช้ตำแหน่งเมาส์/นิ้ว ได้ `data-nozoom` อัตโนมัติ (ไม่ zoom เพราะตำแหน่งกดจะเพี้ยน)
  - กล่อง "เล่นในห้องเรียน" ของ kit กลายเป็นแท็บที่ 3 • กล่องเพิ่มของเกม (เลือกบท ข้อมูลห้อง) ไหลต่อในคอลัมน์ซ้าย (`kx-extra`)
  - ขั้นตอน "อัปเดตเกม" ข้อ 4.7 รัน `python3 tools/shell.py --kit` ทุกครั้ง
- **อัปเดตเกม รอบ 6**: เพิ่ม `wk-closet-tidy`, `wk-paper-lab`, `wk-work-day` (การงานอาชีพ ป.4) • เกมเดิมไม่มีการแก้บน claude.ai
- ก่อนหน้านี้: 2.15–2.23 (ธนาคารแต้ม, แต้มเข้าเรียน, ห้องแต่งตัว, รหัสผ่านนักเรียน, ภารกิจ, แผนที่บท, ต่อเนื่อง/เหรียญ, หน้าแรกว้าว) — ดู `คู่มืออัปเดต.md`

## 5. สิ่งที่ค้าง
- [ ] **ผู้ใช้ยังต้องวาง KruAu 2.24.0** (`js_Core`, `js_Home`) ใน Apps Script แล้ว Deploy เวอร์ชันใหม่ — ยังไม่ได้ยืนยันว่าทำแล้ว
  ย้อนกลับ: จัดการการทำให้ใช้งานได้ → เลือกเวอร์ชัน 2.23.0
- [ ] ยังไม่ได้เปิดเช็กหน้าตาเกมใหม่บนเว็บจริง (session นี้เข้า `tanasakbspc01-byte.github.io` ไม่ได้ — โดน proxy ปฏิเสธ)
- [ ] ผู้ใช้จะวาง `แม่แบบเกม-claude-ai.md` ในคำสั่งโปรเจกต์ claude.ai — ยังไม่ได้ลองสร้างเกมจริงตามกติกานี้
- [ ] ยังไม่ใส่หน้าตาใหม่: ห้องแต่งตัว (`games/closet`), `p4-bubbles-cam`, `p5-runner-tilt` (ใช้ `lib/kit.js`)
- [ ] เกม `rv4/5/6-ask-class` (เครื่องมือครู สุ่มถาม) ไม่ใช้หน้าเริ่มของ kit จึงไม่ได้หน้าตาใหม่ (มีปุ่มเต็มจอของตัวเองแล้ว)
- [ ] branch `game-shell` ทั้ง 2 repo merge แล้ว — ผู้ใช้ลบเองบน GitHub ได้

## 6. บั๊กและข้อจำกัดที่รู้
- **`/home/user/KruAu_dev/` ไม่อยู่ใน GitHub** (ไม่ใช่ git repo, 27MB) ถ้าแชตใหม่ได้เครื่องใหม่ ชุดทดสอบ/`build.py`/`audit_shell.js` จะหายไป และ `/home/claude/ac`, `/home/claude/ws` ไม่มีในเครื่องนี้แล้ว
  → ถ้าไม่มี ให้ทดสอบด้วย Playwright ตรง ๆ และแจ้งผู้ใช้
- ที่จอ 1366 ในกรอบ KruAu ยังมี ~106 เกมที่หน้าเล่นต้องเลื่อนนิดหน่อย (เนื้อหาสูงเกิน ย่อต่ำกว่า 0.85 แล้วตัวหนังสือเล็กเกิน) เช่น `frog` (สระบัวใหญ่), `q-sudoku`, `wk-dream-job` (~60–150px), `g6-3-sew`, `tm4-3-timetable` — โหมดเต็มจอส่วนใหญ่พอดี
- `rv*-random-box` หน้าเริ่มเลื่อนได้ 30–90px (ปุ่มด่านยังเห็นครบ)
- `1_Main.gs` `APP_VERSION` = 2.19.0 ต่างจาก `js_Core` 2.24.0 — **ตั้งใจ** (แก้ 1_Main เฉพาะรอบที่แก้ไฟล์นั้น)
- เปิด `Index.html` หรือ `js_*.html` ในแอปโหมดรูปตา 👁 จะดูเพี้ยน — ให้กด `</>` ก่อนคัดลอก (ไม่ใช่บั๊ก)
- อย่าลบ `tools/__pycache__/*.pyc` ที่ git ติดตามไว้ (`build_gd`, `gd_chapters`) — ลบได้เฉพาะไฟล์ที่ไม่ได้ติดตาม (`git status` ขึ้น `??`)
- `http.server` ที่รันเบื้องหลังตายระหว่างคำสั่ง → เปิดใหม่ด้วย `nohup` ก่อนรันทดสอบ

## 7. วิธีรันโปรเจกต์

### เว็บหลัก (game-kruau)
```bash
python3 /home/user/KruAu_dev/build.py
```
ได้ `/home/user/KruAu_dev/out/preview.html` + ตรวจกติกา Apps Script (ต้องขึ้น ✅ ผ่านทั้งหมด)

```bash
cd /home/user/KruAu_dev && for t in test*.js; do node $t || echo "FAIL $t"; done
```
ใช้จริง: ผู้ใช้วางไฟล์ใน Apps Script → ทำให้ใช้งานได้ → จัดการ → แก้ไข → เวอร์ชันใหม่ → ทำให้ใช้งานได้ (ลิงก์เดิม)

### เกม (kruau-motion-games)
```bash
cd /home/user/kruau-motion-games && python3 tools/relink.py && python3 tools/bridge.py && python3 tools/shell.py --kit
```

```bash
cd /home/user/kruau-motion-games && nohup python3 -m http.server 8765 >/dev/null 2>&1 &
```

```bash
cd /home/user/KruAu_dev && nohup python3 -m http.server 8766 >/dev/null 2>&1 &
```

```bash
cd /home/user/KruAu_dev && node audit_shell.js wk-
```
(`audit_shell.js` ไม่ใส่ prefix = ตรวจทุกเกม ~6 นาที • `node test_shell.js` ตรวจ 4 เกมนำร่อง)

### อัปเดตเกม (เร็ว)
- อ่านชีต แท็บ Media คอลัมน์ `url` (Google Sheets `get_values` ช่วง `Media!B2:H2000`) หารหัสที่ยังไม่อยู่ใน `games.json`
- เกมเดิม: `list_artifacts` (limit 500) ครั้งเดียวได้ `version` = เวลาแก้ล่าสุด (unix) ของทุก artifact — เทียบกับเวลา commit "อัปเดตเกม" ครั้งก่อน แล้ว `list_files` เฉพาะเกมที่ใหม่กว่า
- เขียน `games.json` ด้วย `json.dumps(book, ensure_ascii=False, indent=1)` (รูปแบบเดียวกับ bridge.py ไม่งั้น diff ทั้งไฟล์)

### git
```bash
git -c push.negotiate=true push -q origin main
```
(ลองซ้ำได้ 4 ครั้ง แล้วเช็กด้วย `git ls-remote origin main`)
