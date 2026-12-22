# kruau-motion-games — กติกาสำหรับ Claude

repo นี้เก็บเกมของเว็บ KruAu (GitHub Pages: https://tanasakbspc01-byte.github.io/kruau-motion-games/)
เว็บ KruAu อ่าน `games.json` เพื่อเปลี่ยนลิงก์ claude.ai เป็นเกมใน repo นี้อัตโนมัติ (claude.ai เปิดซ้อนในเว็บอื่นไม่ได้)

## เมื่อผู้ใช้พิมพ์ "อัปเดตเกม" (หรือคล้ายกัน) — ไม่ต้องขอลิงก์ ให้หาเอง
1. อ่านชีต KruAu (Google Sheet id `1hWyIK-_z5f8mTiIdC3Ch0Elsw5Zr5DwuBKKs6GweGBs`) แท็บ **Media** คอลัมน์ `url`
   ด้วย Google Drive connector (`read_file_content`)
2. เลือกแถวที่ url เป็น `claude.ai/artifact/<รหัส>` (หรือ `claude.ai/public/artifacts/<รหัส>`) ที่ **ยังไม่มี** ใน `games.json`
   ถ้าผู้ใช้แปะลิงก์มาในแชทด้วย ให้รวมลิงก์เหล่านั้นด้วย
3. ดึงเกมด้วยเครื่องมือ Artifact: `list` scope `files` ดูว่ามีกี่ไฟล์ → `read` ด้วย `paths` ให้ครบทุกไฟล์ (index.html, kit.js, kit.css …)
   - ตรวจว่าไม่มี `window.claude` (API เฉพาะ claude.ai) ถ้ามี ให้แจ้งผู้ใช้ ห้ามย้ายแบบเงียบ ๆ
     (ยกเว้น `claude.use("downloads")` สำหรับดาวน์โหลด PDF — relink.py ใส่ `kruau-shim.js` ให้ดาวน์โหลดผ่านเบราว์เซอร์ได้เอง แค่แจ้งผู้ใช้ว่าใช้ได้)
4. วางไว้ที่ `games/<ชื่อโฟลเดอร์ภาษาอังกฤษสั้น ๆ>/` ทุกไฟล์ในโฟลเดอร์เดียวกัน (แต่ละเกมมี kit ของตัวเอง ห้ามใช้ร่วมกัน)
4.5 หลังวางไฟล์ (ทั้งเกมใหม่และเกมที่ซิงก์) รัน `python3 tools/relink.py` — เปลี่ยนลิงก์ claude.ai/artifact/<รหัส> ในเกม (เช่น ปุ่มไปเกมพี่น้อง) เป็น `../<โฟลเดอร์>/` ให้เปิดในกรอบเว็บ KruAu ได้ และบันทึก sha ต้นฉบับไว้ใน games.json ช่อง `upstream`
4.6 ต่อจาก relink รัน `python3 tools/bridge.py` — ต่อท้าย `tools/kruau-bridge.js` (ธนาคารแต้ม KruAu: ส่งด่าน/ดาวให้เว็บ KruAu ตอนหน้าสรุปผลเปิด และแสดงกล่อง 🪙) เข้า `kit.js` ที่มี `K.mount` (ถ้ามี bridge รุ่นเก่าอยู่ จะแทนด้วยรุ่นปัจจุบัน — แก้ `tools/kruau-bridge.js` ที่เดียวแล้วรันซ้ำ)
   เกมนอกชุด kit (ตาราง `NONKIT` ใน bridge.py: hu-*, pose-*, m5-pose, sudoku-race, quick-calc-race, math-genius, amath-trainer, amath-board, pizza-twins) bridge.py คัดลอก `kruau-bridge.js` ไปในโฟลเดอร์เกม + แทรก `<script src="kruau-bridge.js">` + แทรก `KRUAU_BRIDGE.report({level, stars, acc, sig})` ตรงจุดจบรอบ
   ถ้าสคริปต์เตือน ⚠️ หาจุดจบรอบไม่เจอ (เกมถูกแก้บน claude.ai) ให้หาจุดจบรอบใหม่แล้วแก้ anchor ในตาราง NONKIT • เกมใหม่นอกชุด kit ที่มีจุดจบรอบชัด ให้เพิ่มแถวในตาราง (amath-clock ไม่มีจุดจบรอบ จึงไม่ส่งแต้ม)
   เกมนอกโฟลเดอร์ games/ (ตาราง `EXTRA` ใน bridge.py): `lib/kit.js` (kit กลางของ p4-bubbles-cam, p5-runner-tilt) และ `media/m3-times-game` ก็ได้ bridge ด้วย
   bridge.py เขียนแผนที่ `points` ใน games.json (`"games/<โฟลเดอร์>/": 1|0`, `"p4-bubbles-cam/": 1`, `"media/<โฟลเดอร์>/": 0` …) ให้หลังบ้าน KruAu แสดง 🪙 ส่งแต้มได้ / ⚪ ไม่ส่งแต้ม — รัน bridge.py ทุกครั้งที่เพิ่ม/ย้ายเกม แผนที่จะตรงเอง
   (เกมที่ซิงก์ใหม่จาก claude.ai จะได้ bridge คืนอัตโนมัติ และบันทึก sha ต้นฉบับใน `upstream` ให้) ห้ามแก้ `tools/kruau-bridge.js` เพื่อเกมใดเกมหนึ่ง
4.7 ต่อจาก bridge รัน `python3 tools/shell.py --kit` — ใส่หน้าตาใหม่ (แถบบนแถบเดียว ชื่อขึ้นครั้งเดียว จำชื่อผู้เล่นข้ามเกม + ปุ่ม "ไม่ใช่ฉัน" เลือกด่านเห็นทันที แท็บวิธีเล่น/คะแนน ปุ่มเต็มจอ หน้าเล่นพอดีจอ)
   ให้เกมชุด kit ทุกเกม + อัปเดตเกมที่ใส่ไว้แล้ว (เกมที่ซิงก์ใหม่จาก claude.ai จะได้หน้าตาใหม่คืนเอง) แล้วลบ `tools/__pycache__`
   ไฟล์อยู่ที่ `tools/kruau-shell.js` + `tools/kruau-shell.css` (แก้ที่นี่ที่เดียวแล้วรันซ้ำ ห้ามแก้ kit.js ของเกม) • CSS เฉพาะเกมใส่ `tools/shell-extra/<โฟลเดอร์>.css`
   เกมที่ใช้ตำแหน่งเมาส์/นิ้ว (ลาก เล็ง วาด) shell.py ใส่ `data-nozoom` ให้เอง (ไม่ย่อ/ขยายหน้าเล่น ตำแหน่งที่กดจะได้ไม่เพี้ยน)
   กติกาสร้างเกมฝั่ง claude.ai ให้เข้ากับหน้าตาใหม่: `แม่แบบเกม-claude-ai.md` (ถ้าแก้ขนาดใน kruau-shell ให้แก้ตัวเลขในไฟล์นั้นด้วย)
   เกมนอกชุด kit ใหม่: `python3 tools/shell.py <โฟลเดอร์>` ได้ปุ่มเต็มจอ • ตรวจทุกเกม: `node /home/user/KruAu_dev/audit_shell.js` (ถ้ามีโฟลเดอร์นั้น)
5. เพิ่มใน `games.json`: `"<รหัส>": {"folder": "<โฟลเดอร์>", "title": "<ชื่อเกม>"}`
6. เพิ่มการ์ดใน `index.html` (หัวข้อ "เกมทั้งหมด") และแถวในตาราง `README.md`
7. ทดสอบเปิดทุกเกมใหม่ด้วย Playwright (file://) ต้องไม่มี page error
7.5 **ซิงก์เกมเก่าที่ผู้ใช้แก้บน claude.ai ด้วยทุกครั้ง** (ผู้ใช้คาดหวังว่า "อัปเดตเกม" = ทั้งเพิ่มเกมใหม่และอัปเดตเกมเดิม):
   ทุกรหัสใน `games.json` → `Artifact list` scope `files` เทียบ sha256 ที่ list แสดง (8 ตัวแรก) หรือขนาดไฟล์ (index.html, kit.js, kit.css, block.* …) กับไฟล์ใน `games/<โฟลเดอร์>/`
   **ถ้า games.json มี `upstream` ของไฟล์นั้น ให้เทียบ sha จาก list กับค่า upstream แทน** (ไฟล์ในเครื่องถูก relink แล้ว sha จึงต่างเสมอ) — ไฟล์ที่อ่านมาใหม่ต้องรัน relink อีกครั้ง
   ไฟล์ไหนขนาดต่างหรือมีไฟล์ใหม่ → `read` ไฟล์นั้นมาทับ (ไฟล์ที่ไม่เปลี่ยนไม่ต้องอ่าน ประหยัด) แล้วเช็ค `<title>` ว่าเปลี่ยนไหม ถ้าเปลี่ยนให้แก้ games.json/การ์ด/README ด้วย
   ทดสอบ Playwright เฉพาะเกมที่เปลี่ยน
8. commit + push ขึ้น `main` แล้วบอกผู้ใช้เป็นภาษาไทย: ย้ายเกมใหม่ไหนบ้าง + อัปเดตเกมเดิมกี่เกม และ "รอ 1–3 นาทีแล้วเกมจะเปิดในเว็บ KruAu ได้เอง ไม่ต้องแก้ลิงก์"

ห้ามแก้ชีตของผู้ใช้ ห้ามแก้ repo KruAu (game-Kruau) ในงานนี้ — ไม่ต้องให้ผู้ใช้วางไฟล์โค้ดใหม่

## สื่อการสอน (โฟลเดอร์ `media/`)
- สื่อการสอน (บทเรียนโต้ตอบ ใบความรู้ ใบงาน) อยู่ที่ `media/<ชื่อโฟลเดอร์>/` ลิงก์ `https://tanasakbspc01-byte.github.io/kruau-motion-games/media/<โฟลเดอร์>/`
  ผู้ใช้วางลิงก์นี้ในหลังบ้าน KruAu ได้ตรง ๆ (ไม่ต้องผ่าน games.json และไม่ต้องแก้ repo game-Kruau)
- สื่อใหม่: คัดลอก `kit.js` + `kit.css` จากสื่อเดิมมาไว้ในโฟลเดอร์ใหม่ แล้วเขียน `index.html` ตามแบบสื่อเดิม
  (`<section class="slide">` ต่อกันใน `.stage`, เศษส่วนเขียน `{3/4}` จำนวนคละ `{2 3/4}`, แบบทดสอบ `data-quiz` + `Kit.quizzes`, คัดแยก `data-sorter`, เรียงลำดับ `data-order`)
- kit ย่อสไลด์ให้พอดีจออัตโนมัติ (ปุ่ม 🔍) — หน้าที่ตั้งใจให้เลื่อนอ่าน (เช่น ใบงานสำหรับพิมพ์) ใส่ `data-nofit` ที่ `<section>` • ปุ่มเต็มจอ ถ้าเปิดซ้อนในกรอบที่ห้ามเต็มจอ (iPad) จะเปิดแท็บใหม่ที่หน้าเดิม (`#s=<เลขหน้า>`)
- ทุกสื่อต้องมีปุ่ม ✏️ ปากกาเขียนบนสไลด์ และ 🎥 กล้องมุมจอ/อัดวิดีโอ: คัดลอกบล็อก `<style id="kruau-tools">` และ `<script id="kruau-tools">` จากสื่อเดิม (เช่น `media/wk4-careers/index.html`) ไปวางก่อน `</body>`
- ใบงานพิมพ์ได้ `media/m<ชั้น>-worksheets/` (สร้างจาก /home/claude/ws: `page.html` + `ws<ชั้น>.js`, ลิงก์รายบท `#ch<บท>`) เป็นหน้ากระดาษ A4 ไม่ใช้ kit จึงไม่ต้องมีบล็อก kruau-tools (เช่นเดียวกับ `media/m3-times-sheets/` ใบงานสูตรคูณ และ `media/m3-times-game/` เกมเต็มจอที่ไม่ใช้ kit)
- ชื่อโฟลเดอร์: `m<ชั้น>-...` คณิตศาสตร์, `wk<ชั้น>-...` การงานอาชีพ, `th-read<ขั้น>-...` ภาษาไทยอ่านออกเขียนได้, `ac<ชั้น>-...` ป้องกันการทุจริต (สร้างจาก /home/claude/ac/build_ac.py), `hs<ชั้น>-...` ประวัติศาสตร์ (build_hs.py), `wk<ชั้น>-u<หน่วย>-...` การงานอาชีพรายหน่วย (build_wk.py), `ar<ชั้น>-...` ศิลปะ (build_ar.py), `gd<ชั้น>-...` แนะแนว (หน้ารวม `gd4-hub` + บทละโฟลเดอร์ `gd4-ch<บท>-...` สร้างจาก `tools/build_gd.py` ใช้หน้าตาสื่อคณิต ป.4 ดาวเก็บใน localStorage `kruau-gd4-<โฟลเดอร์>`) — ใช้ /home/claude/ac/kitpage.py ร่วมกัน (ทุกชั้น เสียงอ่านใช้ speechSynthesis th-TH) — เพิ่มการ์ดใน `index.html` หัวข้อ "สื่อการสอน" และแถวใน `README.md`
- ทดสอบด้วย Playwright ที่ขนาด iPad (820×1180, 1180×820) และโน้ตบุ๊ก (1366×768) ต้องไม่มี page error และไม่ล้นแนวนอน
