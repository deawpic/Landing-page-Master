# Landing-page-Master — คู่มือ Vibe Design & Vibe Coding ฉบับสมบูรณ์

**อยากได้เว็บสวยระดับประกวด แต่ไม่อยากมานั่งเขียน CSS ทีละบรรทัด?**
`Landing-page-Master` คือ **Agent Harness** ที่ออกแบบมาเพื่อสาย **Vibe Design** และ **Vibe Coding** โดยเฉพาะ — แค่คุณบอก *"ความรู้สึก แบรนด์ และสิ่งที่อยากให้คนเห็น"* ระบบจะดึงต้นแบบงานระดับ Creative Developer ทั้ง 10 สไตล์จาก [ohmiler/awesome-frontend-prompts](https://github.com/ohmiler/awesome-frontend-prompts) และทักษะเฉพาะทาง **18 Skills** มาช่วยปั้น Landing Page ที่สวย ไม่จำเจ (Anti-Slop) อ่านง่าย ปลอดภัย และพร้อมใช้งานจริง

---

## สารบัญ

1. [Vibe Design vs Vibe Coding คืออะไร](#1-vibe-design-vs-vibe-coding-คืออะไร)
2. [เริ่มได้ใน 60 วินาที (Copy & Vibe)](#2-เริ่มได้ใน-60-วินาที-copy--vibe)
3. [คู่มือ Vibe Design: บอกอารมณ์ ไม่ต้องบอกโค้ด](#3-คู่มือ-vibe-design-บอกอารมณ์-ไม่ต้องบอกโค้ด)
4. [เลือก Vibe ของคุณจาก 10 Mood Boards](#4-เลือก-vibe-ของคุณจาก-10-mood-boards)
5. [คู่มือ Vibe Coding: วงรอบการปั้นเว็บ 4 รอบ](#5-คู่มือ-vibe-coding-วงรอบการปั้นเว็บ-4-รอบ)
6. [คลังคำสั่ง Prompt สำเร็จรูป (Vibe Prompt Playbook)](#6-คลังคำสั่ง-prompt-สำเร็จรูป-vibe-prompt-playbook)
7. [เช็กลิสต์แก้หน้าเว็บที่ดูเป็น AI (De-Slop Guide)](#7-เช็กลิสต์แก้หน้าเว็บที่ดูเป็น-ai-de-slop-guide)
8. [ราวกั้นคุณภาพอัตโนมัติ (Vibe Safely)](#8-ราวกั้นคุณภาพอัตโนมัติ-vibe-safely)
9. [ภาคผนวก: คำสั่ง Harness CLI สำหรับคุมงานเชิงลึก](#9-ภาคผนวก-คำสั่ง-harness-cli-สำหรับคุมงานเชิงลึก)
10. [โครงสร้างโฟลเดอร์ & การแก้ปัญหาที่พบบ่อย](#10-โครงสร้างโฟลเดอร์--การแก้ปัญหาที่พบบ่อย)

---

## 1. Vibe Design vs Vibe Coding คืออะไร

```mermaid
flowchart LR
    Vibe["<b>ความรู้สึกในหัวคุณ</b><br/>(Mood, Brand, Story)"] --> VD["<b>Vibe Design</b><br/>แปลอารมณ์เป็น Palette,<br/>Typography, Rhythm &amp; Avoid List"]
    VD --> VC["<b>Vibe Coding</b><br/>สั่ง AI ปั้นโค้ด, ปรับ Motion,<br/>เกลา Copy &amp; Polish ทีละรอบ"]
    VC --> Gate["<b>Harness Guardrails</b><br/>WCAG 2.2 AA, SEO, Security,<br/>No Slop &amp; Zero-Test Default"]
    Gate --> Live["<b>Landing Page พร้อมใช้งาน</b><br/>แยกโปรเจกต์ใน sites/slug/"]
```

| มิติ | Vibe Design (ออกแบบด้วยความรู้สึก) | Vibe Coding (เขียนเว็บด้วยการสนทนา) |
| :--- | :--- | :--- |
| **คำถามหลัก** | *"อยากให้คนเข้าเว็บแล้วรู้สึกยังไงใน 3 วินาทีแรก?"* | *"หน้า Hero, การเลื่อน และปุ่ม CTA ทำงานลื่นหรือยัง?"* |
| **สิ่งที่คุณพิมพ์** | บรรยากาศ, อารมณ์สี, คำเปรียบเทียบ (เช่น *เหมือนเดินแกลเลอรีคอนกรีต*) | คำสั่งปรับทีละจุด (เช่น *ลดความแออัด Hero, เพิ่มจังหวะ reveal นุ่มๆ*) |
| **สิ่งที่ระบบจัดการให้** | จับคู่ 10 Archetypes, ตรวจ Contrast WCAG 2.2 AA, วางโครงสร้าง AIDA/PAS | เขียน React/TS/Tailwind/GSAP แยกใน `sites/<slug>/`, ตรวจ SEO & Security |
| **Skill เบื้องหลังหลัก** | `landing-page-architect`, `atelier-ui`, `design-taste-frontend` | `frontend-development`, `cinematic-ui-ux`, `gpt-taste`, `tailwind-patterns` |

---

## 2. เริ่มได้ใน 60 วินาที (Copy & Vibe)

คุณ **ไม่จำเป็นต้องจำคำสั่ง Terminal** ถ้าทำงานผ่าน AI Coding Agent (เช่น Antigravity, Claude Code, Cursor หรือ Codex) แค่ก๊อป Prompt ด้านล่างไปวางและแก้ชื่อแบรนด์ได้เลย:

### แบบ A: ขอ Blueprint ก่อนลงมือทำ (แนะนำสุดสำหรับ Vibe Design)
> "ใช้ `Landing-page-Master` ออกแบบ Vibe Blueprint ให้แบรนด์ **[ชื่อแบรนด์]** ธุรกิจ **[ประเภทธุรกิจ]** อยากได้ความรู้สึก **[เช่น สงบ หรู แบบรีสอร์ทญี่ปุ่น]** เป้าหมายหลักคือให้คน **[เช่น จองโต๊ะ / ทดลองใช้ฟรี]** ขอโทนสี ฟอนต์ โครงสร้างแต่ละ section และรายการสิ่งที่ไม่ควรทำ"

### แบบ B: สร้างทั้ง Blueprint และเตรียมสั่งโค้ดในคำสั่งเดียว
> "สร้าง landing page สไตล์ Vibe Coding สำหรับ **[ชื่อแบรนด์]** ใน `sites/[slug]` โดยอิง archetype ที่เข้ากับ **[อธิบายอารมณ์ที่ต้องการ]** ใช้ React + TypeScript + Tailwind CSS + GSAP เน้นช่องว่างหายใจได้ หลีกเลี่ยงการ์ดซ้ำๆ แบบ SaaS ทั่วไป และตรวจผ่าน `audit-page` ให้ด้วย"

---

## 3. คู่มือ Vibe Design: บอกอารมณ์ ไม่ต้องบอกโค้ด

### สูตร 5 ชิ้นของ Vibe Brief ที่ได้ผลดี

| ชิ้นส่วน | คำอธิบายสั้นๆ | ตัวอย่าง |
| :--- | :--- | :--- |
| **1. Who (แบรนด์คือใคร)** | ชื่อ + สินค้า/บริการ | *Kiri Matcha คาเฟ่มัทฉะออร์แกนิก* |
| **2. Vibe (ความรู้สึกหลัก)** | อารมณ์ 2–3 คำ หรือสถานที่ที่คล้าย | *เงียบ สงบ อบอุ่น เหมือนบ้านไม้ในเกียวโต* |
| **3. Hero Moment (ภาพจำแรก)** | เปิดเว็บมาเจออะไรก่อนเลย | *ภาพถ้วยมัทฉะเต็มจอพร้อมไอน้ำและชื่อแบรนด์ฟอนต์ Serif* |
| **4. 1 Action (เป้าหมายเดียว)** | อยากให้คนกดอะไร | *ปุ่มเดียว: จองรอบชิมชา* |
| **5. Anti-Vibe (สิ่งที่เกลียด)** | บอกชัดๆ ว่าไม่อยากได้แบบไหน | *ไม่เอาป๊อปอัปนับถอยหลัง ไม่เอาสีเขียวสะท้อนแสง ไม่เอาการ์ดรีวิวรกๆ* |

### เทียบ Prompt กว้างๆ (AI Slop) vs Vibe Design Prompt (งานมีตัวตน)

| Prompt ทั่วไป (มักได้เว็บซ้ำๆ) | Vibe Design Prompt (ได้งานตรงใจตั้งแต่รอบแรก) |
| :--- | :--- |
| *"สร้างเว็บขายหูฟังให้ดูทันสมัย"* | *"สร้าง landing page หูฟังไร้สายชื่อ VOID ให้เหมือนชมภาพยนตร์โฆษณาสินค้าหรูบนพื้นดำ obsidian แสงเฉียงคมๆ ฟอนต์ใหญ่ซ้อนหลังตัวสินค้า เลื่อนลงแล้วค่อยๆ แยกชิ้นส่วน (exploded view) ไม่เอาการ์ดสีรุ้งและไม่เอา glassmorphism เยอะๆ"* |
| *"ทำเว็บ SaaS AI สวยๆ"* | *"ทำ landing page ห้องวิจัย AI ชื่อ VectorMind โทนขาวสะอาดแบบงานตีพิมพ์วิทยาศาสตร์ ฟอนต์ Swiss คมๆ มีกราฟความสัมพันธ์ข้อมูลสีน้ำเงิน `#004CFF` **ห้าม** ใช้ธีมมืดสีม่วงและรูปหุ่นยนต์"* |
| *"ออกแบบเว็บขายสกินแคร์"* | *"ออกแบบหน้าเว็บสกินแคร์ธรรมชาติ Sora Botanicals อารมณ์เหมือนสปาญี่ปุ่นช่วงเช้า สีครีมงาช้าง `#F6F3EA` กับเขียวเซจ `#A6B69B` เน้นรูปมาโครพื้นผิวและพื้นที่ว่างเยอะๆ"* |

---

## 4. เลือก Vibe ของคุณจาก 10 Mood Boards

อ้างอิงจากคลัง [ohmiler/awesome-frontend-prompts](https://github.com/ohmiler/awesome-frontend-prompts) — คุณสามารถระบุรหัสในวงเล็บ (เช่น *"ใช้ vibe `09-strata`"*) หรือแค่บรรยายอารมณ์ ระบบจะจับคู่ให้อัตโนมัติ

| รหัส | ชื่อ & Vibe | ความรู้สึกเมื่อเปิดเว็บ | ชุดสีหลัก | ตัวอย่างคำสั่งสั้นๆ |
| :--- | :--- | :--- | :--- | :--- |
| `01-void` | **VOID** — Luxury Dark | หรู คม เงียบ ลึกลับ แบบโฆษณาสินค้าไฮเอนด์ | `#080808` `#D4D4D8` `#F5F5F4` | *"อยากได้ฟีลหรู มืด เน้นตัวสินค้าลอยกลางแสง"* |
| `02-forma` | **FORMA** — Swiss Editorial | คมชัด มีระบบ แบบนิตยสารดีไซน์หรือพอร์ตโฟลิโอ | `#F3F1EB` `#101010` `#FF3217` | *"ฟีลนิตยสารดีไซน์ เส้นกริดชัดๆ ฟอนต์ใหญ่"* |
| `03-orbital` | **ORBITAL** — Sci-Fi Tech | ล้ำ แม่นยำ แบบห้องควบคุมยานอวกาศ | `#020611` `#53E5FF` `#E6F4FF` | *"ฟีลไซไฟ ห้องบังคับการ มีเส้นพิกัดและ telemetry"* |
| `04-brut` | **BRUT.** — Street Chaos | แสบ ดิบ สนุก ขอบหนา สีจี๊ด แบบซีนพังก์ | `#EFFF00` `#000000` `#FF38A4` `#153BFF` | *"ฟีลสตรีทแวร์ สีจี๊ด ขอบดำหนา มีสติกเกอร์ลอย"* |
| `05-aether` | **AETHER** — Botanical Calm | นุ่มนวล ผ่อนคลาย เหมือนสวนพฤกษศาสตร์ | `#F6F3EA` `#A6B69B` `#203A2D` `#BB826A` | *"ฟีลธรรมชาติ สกินแคร์ สปา สบายตา พื้นที่เยอะ"* |
| `06-velocity` | **VELOCITY** — Speed & Power | เร็ว แรง ดุดัน แบบโฆษณาซูเปอร์คาร์ | `#0A0A0A` `#FF4D00` `#292929` `#F4F4F0` | *"ฟีลมอเตอร์สปอร์ต ดุดัน เน้นสปีดและการปรับแต่ง"* |
| `07-nocturne` | **NOCTURNE** — Wabi-Sabi | เงียบ ลึกซึ้ง ชวนช้าลง แบบเรียวกังญี่ปุ่น | `#F2EEE5` `#252421` `#A58B61` `#53634D` | *"ฟีลญี่ปุ่น มินิมอล อบอุ่น แบบโรงแรมเงียบสงบ"* |
| `08-frequency` | **FREQUENCY** — Sonic Art | มีพลัง ดิบ เรืองแสง แบบเทศกาลดนตรีใต้ดิน | `#030303` `#8B00FF` `#C5FF00` `#FFFFFF` | *"ฟีลคอนเสิร์ต งานศิลปะดิจิทัล ตอบสนองเสียง"* |
| `09-strata` | **STRATA** — Gallery Space | สงบ เรียบ มีระดับ แบบพิพิธภัณฑ์สถาปัตยกรรม | `#D6D3CD` `#F8F7F3` `#242424` `#A35236` | *"ฟีลแกลเลอรีสถาปัตยกรรม เลื่อนดูแบบแนวนอน"* |
| `10-synapse` | **SYNAPSE** — Light Scientific | ฉลาด โปร่ง สะอาด แบบวารสารวิจัยอนาคต | `#F7F8FA` `#101114` `#004CFF` `#DDE1E8` | *"ฟีล AI/SaaS พื้นขาวสะอาด แบบวิทยาศาสตร์"* |

### เทคนิค Vibe Mixing (ผสม 2 สไตล์ให้แบรนด์มีเอกลักษณ์)
> *"ขอ **โครงสร้างและพื้นที่ว่าง** แบบ `09-strata` (แกลเลอรีแนวนอนสะอาดๆ) แต่ใช้ **ความอบอุ่นของสีและฟอนต์** แบบ `07-nocturne` (กระดาษสา + ทองด้าน)"*

หรือสั่งผ่าน CLI โดยตรง:

```powershell
# ผสมโครงสร้าง 09-strata กับพาเลตต์/ฟอนต์ 07-nocturne พร้อมตรวจ WCAG 2.2 AA
python -m harness.cli route --brand "Baan Kiri" --archetype 09-strata --palette-from 07-nocturne --brief "สตูดิโอสถาปัตยกรรมอบอุ่นสไตล์ญี่ปุ่น" --export

# เสกโปรเจกต์เริ่มต้นที่ sites/baan-kiri/ (DESIGN.md, index.html, src/tokens.css, src/styles.css)
python -m harness.cli scaffold --site-slug baan-kiri --brand "Baan Kiri" --archetype 09-strata --palette-from 07-nocturne
```

---

## 5. คู่มือ Vibe Coding: วงรอบการปั้นเว็บ 4 รอบ (+ Visual Self-Audit Loop)

อย่าพยายามสั่งแก้ทุกอย่างในแชทเดียว! Vibe Coding ที่สวยและไม่พังคือการเดินเป็น **4 รอบสั้นๆ** โดยคั่นด้วย **Visual Self-Audit Loop** (เปิดเบราว์เซอร์แคปภาพหน้าจอ Desktop `1440px` และ Mobile `375px` มาให้ Agent วิจารณ์และแก้ด้วยสายตาจริง):

```mermaid
flowchart TD
    R1["<b>รอบ 1: Tokens &amp; Hero Only</b><br/>อ่านไฟล์ Archetype เต็ม + ปั้น Hero"] --> VA1{"<b>Hero Visual Self-Audit</b><br/>Browser 1440px &amp; 375px"}
    VA1 -- "แข็งทื่อ / ล้นจอ" --> R1
    VA1 -- "ผ่าน" --> R2["<b>รอบ 2: Narrative, Showcase &amp; Motion</b><br/>Editorial Grid + transform/opacity"]
    R2 --> R3["<b>รอบ 3: Copy, Proof &amp; Conversion</b><br/>เกลาพาดหัว, ตัดคำเยิ่นเย้อ, 1 Primary CTA"]
    R3 --> R4["<b>รอบ 4: Full-Page De-Slop &amp; Audit</b><br/>Browser 1440px &amp; 375px + audit-page"]
    R4 -- "พบ AI Slop / เพี้ยน" --> R2
    R4 -- "ผ่านครบ" --> Ship["<b>พร้อมส่งมอบ</b><br/>Visual + Static Pass"]
```

| รอบ | เป้าหมาย | กฎเหล็กของรอบนี้ |
| :--- | :--- | :--- |
| **รอบ 1: Tokens & Hero Only** | เปิดมาเห็น *"ใช่เลย อารมณ์นี้!"* | อ่านไฟล์ `prompts/awesome_frontend/<id>.md` แบบเต็มไม่ย่อ สร้างเฉพาะ Tokens + **Hero Section** แล้วเปิดเบราว์เซอร์แคปภาพ Desktop `1440px` / Mobile `375px` ตรวจก่อนไปต่อ |
| **รอบ 2: Narrative, Showcase & Motion** | เว็บ *"มีจังหวะและมีชีวิต"* ตอนเลื่อน | วาง Section 2–3 แบบ Asymmetric/Editorial (ห้ามการ์ด SaaS ซ้ำๆ) ใช้เฉพาะ `transform` / `opacity` ลื่นๆ พร้อม `prefers-reduced-motion` |
| **รอบ 3: Copy, Proof & Conversion** | อ่าน 5 วินาทีเข้าใจว่าขายอะไรและกดตรงไหน | ห้ามแต่งสถิติ/รีวิวปลอม (ใช้ `[Demo Data]` หากเป็นตัวอย่าง) ใช้คำชัด จริงใจ และมี CTA หลักเพียงจุดโฟกัสเดียว |
| **รอบ 4: Full-Page Visual Audit & De-Slop** | ตัดกลิ่น *"เว็บ AI ทำ"* ออกให้หมด | แคปภาพทั้งหน้า Desktop `1440px` + Mobile `375px` เทียบ 5-Point Visual Rubric & De-Slop Guide, รัน `audit-page` และแก้เฉพาะจุดที่ยังไม่ผ่าน |

---

## 6. คลังคำสั่ง Prompt สำเร็จรูป (Vibe Prompt Playbook)

ก๊อปคำสั่งเหล่านี้ไปใช้ปรับจูนระหว่างทำ Vibe Coding ได้ทันที:

| สถานการณ์ | Prompt ที่คัดลอกไปใช้ได้เลย |
| :--- | :--- |
| **Hero ยังไม่ว้าว** | *"ปรับส่วน Hero ให้ดูมีน้ำหนักขึ้น ลดข้อความลงเหลือ Headline สั้นคม 1 บรรทัด + คำอธิบายไม่เกิน 18 คำ + ปุ่ม CTA เดียว เพิ่มพื้นที่ว่างด้านข้างและจัดลำดับสายตาใหม่"* |
| **อยากได้ฟอนต์ดูแพงขึ้น** | *"ปรับ Typography ให้มี contrast ชัดขึ้นระหว่าง Display heading กับ Body text ใช้ tracking แน่นขึ้นในหัวข้อใหญ่ และเพิ่ม line-height ให้อ่านสบายในเนื้อหาภาษาไทย"* |
| **ใส่ Motion แบบมีรสนิยม** | *"เพิ่ม scroll reveal แบบนุ่มนวล (fade + translateY เล็กน้อย) เฉพาะจุดสำคัญ ไม่ต้องเด้ง ไม่ต้องช้าจนรำคาญ และปิด animation อัตโนมัติเมื่อผู้ใช้ตั้ง `prefers-reduced-motion`"* |
| **สีสวยแต่อ่านยาก** | *"ตรวจค่า WCAG 2.2 AA contrast ของทุกปุ่มและข้อความบนพื้นหลัง ปรับสีตัวอักษรที่ต่ำกว่า `4.5:1` ให้คมชัดขึ้นโดยยังรักษา mood เดิมของพาเลตต์ไว้"* |
| **ข้อความดูเป็น AI จืดๆ** | *"เขียน Copywriting ใหม่ตามโครงสร้าง AIDA/PAS ตัดคำโฆษณาเวอร์ๆ ออก (เช่น 'ปฏิวัติวงการ', 'ดีที่สุดในโลก') ห้ามแต่งตัวเลขหรือรีวิวปลอม"* |
| **จัดหน้าให้รองรับมือถือ** | *"ตรวจ responsive ที่ความกว้าง 375px, 768px และ 1440px แก้ส่วนที่ล้นแนวนอน ปรับขนาดฟอนต์ด้วย `clamp()` และทำให้ปุ่มกดง่ายบนมือถือ"* |
| **ตรวจความเรียบร้อยก่อนส่ง** | *"รัน `python -m harness.cli audit-page --path sites/<slug>` แล้วสรุปเฉพาะจุดที่ต้องแก้จริง ห้ามเขียนหรือรัน unit test เว้นแต่ฉันสั่ง"* |

### Master Starter Prompts สำหรับ Antigravity Desktop (Copy & Paste)

> [!TIP]
> **Hybrid Model Strategy & เคล็ดลับสำหรับโมเดลระดับ Medium:** หากใช้โมเดลเน้นความเร็ว (เช่น Helium Medium) แนะนำให้สลับไปใช้โมเดลเน้น Reasoning/Coding สูงสุดชั่วคราวใน **Step 1 (วาง `DESIGN.md`, CSS Grid หลัก และ Hero)** หรือย้ำท้ายคำสั่งว่า *"ดูตัวอย่างโครงสร้าง CSS Grid และสัดส่วนฟอนต์ `clamp()` จากไฟล์ archetype ที่เลือกมาใช้เป็นฐาน ห้ามลดทอนโครงสร้างหลัก"* แล้วใช้ **Visual Self-Audit Loop** ตรวจภาพจริงทุกครั้ง

#### คำสั่งเปิด Preview Server สำหรับ Visual Loop

```powershell
# สำหรับเว็บ HTML/CSS/JS ล้วน (ไม่ต้องติดตั้งเพิ่ม)
python -m http.server 4173 --directory sites\<slug>

# สำหรับโปรเจกต์ Vite / React
cd sites\<slug>; npm run dev
```

#### Prompt 1: เริ่มปั้นเว็บใหม่ (Step 1 — Full Archetype + Tokens + Hero Only + Visual Self-Audit)

```text
อ่านกฎทั้งหมดใน @AGENTS.md รวมถึงกฎ MANDATORY VISUAL & EXECUTION PROTOCOL อย่างเคร่งครัด

ฉันต้องการสร้าง Landing Page ให้แบรนด์: [ใส่ชื่อแบรนด์]
ธุรกิจ/สินค้า: [อธิบายสั้นๆ]
อารมณ์ที่ต้องการ (Vibe): [เช่น หรูหรา ลึกลับ / มินิมอลแบบแกลเลอรี / ล้ำยุคแบบไซไฟ]
เป้าหมายหลัก (1 Action): [เช่น จองคิว / สมัครทดลองใช้ / สั่งซื้อ]

เริ่มทำงานตามลำดับดังนี้:
1. เลือก Archetype ที่เหมาะสมที่สุดจาก @prompts/awesome_frontend/ (หรือผสม 2 สไตล์) และอ่านไฟล์ต้นฉบับนั้นให้ครบทุกบรรทัด
2. สร้างโฟลเดอร์โปรเจกต์ที่ sites/[ชื่อ-slug] พร้อมไฟล์ DESIGN.md และ src/tokens.css และสร้าง **เฉพาะส่วน Hero Section** ให้เสร็จสมบูรณ์ก่อน
3. รันเซิร์ฟเวอร์ เปิดเบราว์เซอร์เพื่อแคปภาพหน้าจอ Hero Section ทั้ง Desktop (1440px) และ Mobile (375px) มาตรวจสอบความสวยงาม ระยะห่าง และการซ้อนทับด้วยตัวคุณเอง ปรับแก้จนผ่านเกณฑ์ 5-Point Visual Rubric แล้วค่อยสรุปให้ฉันตรวจก่อนไปทำ Section ถัดไป
```

#### Prompt 2: สร้าง Section ถัดไป (Step 2–3 — Editorial Rhythm + Desktop/Mobile Screenshot Audit)

```text
Hero Section ผ่านแล้ว ให้ดำเนินการสร้าง Section ที่ 2 และ 3 ต่อตามกฎใน @AGENTS.md
- ห้ามใช้ Card Grid สี่เหลี่ยมซ้ำๆ แบบเว็บทั่วไป ให้ใช้การจัดวางแบบ Editorial มีจังหวะใหญ่-เล็ก และพื้นที่ว่างหายใจได้
- ใช้แอนิเมชันเฉพาะ transform / opacity และมี prefers-reduced-motion รองรับ
- เมื่อเขียนโค้ดเสร็จ ให้แคปภาพหน้าจอในเบราว์เซอร์ทั้งขนาด Desktop (1440px) และ Mobile (375px) มาตรวจเช็กความเรียบร้อยและแก้จุดบกพร่องให้เรียบร้อยก่อนรายงานผล
```

#### Prompt 3: ยกระดับหน้าเว็บเดิมที่ดูจืด (De-Slop & Visual Polish Loop)

```text
เปิดหน้าเว็บใน sites/[ชื่อ-slug] บนเบราว์เซอร์ แคปภาพหน้าจอตั้งแต่บนลงล่างทั้ง Desktop (1440px) และ Mobile (375px) แล้ววิจารณ์งานดีไซน์ปัจจุบันตามเช็กลิสต์ De-Slop Guide ใน @README.md และ @.agents/skills/cinematic-ui-ux/SKILL.md

จากนั้นให้ปรับปรุง CSS, Typography Scale (clamp()), การซ้อนเลเยอร์ พื้นที่ว่าง และจังหวะแอนิเมชันใหม่ให้ดูมีมิติและมีเอกลักษณ์เทียบเท่าต้นแบบใน @prompts/awesome_frontend/ แล้วแคปภาพหน้าจอเปรียบเทียบผลลัพธ์พร้อมรัน audit-page อีกครั้ง
```

---

## 7. เช็กลิสต์แก้หน้าเว็บที่ดูเป็น AI (De-Slop Guide)

ถ้าดูเว็บแล้วรู้สึก *"เอ๊ะ... ทำไมมันดูเหมือนเว็บ AI ทั่วไป?"* ให้เช็ก 6 ข้อนี้แล้วสั่งแก้ทีละข้อ:

| อาการ AI Slop ที่พบบ่อย | วิธีสั่งแก้สไตล์ Vibe Designer |
| :--- | :--- |
| พื้นหลังดำ-ม่วงเรืองแสง + ก้อน gradient ลอย | *"เปลี่ยนไปใช้พาเลตต์ของ `02-forma`, `07-nocturne` หรือ `10-synapse` และลด blur glow ลงให้เหลือเท่าที่จำเป็น"* |
| การ์ดสี่เหลี่ยมขอบมนหน้าตาเหมือนกันหมด 3–6 ช่อง | *"เลิกใช้ card grid ซ้ำๆ เปลี่ยนเป็น editorial layout ที่มีจังหวะใหญ่-เล็ก, เส้นคั่น hairline และพื้นที่ว่างสลับกัน"* |
| ข้อความ Hero ยาวเป็นเรียงความ + มีปุ่มแข่งกัน 3 ปุ่ม | *"เหลือแค่ 1 Primary CTA ที่เด่นชัดเจน และย้ายรายละเอียดลงไปเล่าใน section ถัดไป"* |
| มีคำว่า `Lorem ipsum`, `Acme Corp` หรือสถิติเวอร์ๆ | *"ลบ placeholder และตัวเลขสมมติทั้งหมดออก เปลี่ยนเป็นเนื้อหาจริงหรือระบุชัดเจนว่าเป็น `[Demo Data]`"* |
| Animation ใส่ทุกอย่างจนตาลายและกระตุก | *"ลด animation เหลือแค่จุดนำสายตาหลัก 2–3 จุด และ anim เฉพาะ `transform`/`opacity`"* |
| สีตัวอักษรจางกลืนกับพื้นหลัง | *"ตรวจด้วย `design-token-contrast` และดัน contrast ตัวหนังสือปกติให้ถึง `4.5:1`"* |

---

## 8. ราวกั้นคุณภาพอัตโนมัติ (Vibe Safely)

จุดแข็งของ **Vibe Coding ใน `Landing-page-Master`** คือคุณสนุกกับการดีไซน์ได้เต็มที่ โดยไม่ต้องกังวลว่าจะพัง เพราะมี 8 มาตรฐานคอยเฝ้าอยู่เบื้องหลัง:

| มาตรฐาน | ช่วยคุณได้ยังไงแบบเข้าใจง่าย |
| :--- | :--- |
| **1. Red Flag Interceptor** | บล็อกทันทีถ้าเผลอใส่ API Key จริง (`sk-...`), โค้ด XSS (`dangerouslySetInnerHTML`, `eval`), หรือคำสั่งอันตราย |
| **2. Grounding Oracle** | กัน AI มั่วชื่อ package ที่ไม่ได้ติดตั้งใน `package.json` และกันการแต่งสถิติ/รีวิวปลอม |
| **3. Anti-Sycophancy Gate** | AI จะไม่เออออหรือการันตี *"Conversion 100%"* แต่จะชี้จุดเสี่ยงและข้อจำกัดอย่างตรงไปตรงมา |
| **4. Dual-Layer Cache** | จำ Blueprint ที่เคยสร้างด้วย L1 RAM + L2 SQLite WAL ช่วยตอบซ้ำไวมากและประหยัด Token |
| **5. 3-Tier Persona Routing** | พูดภาษาเดียวกับคุณ: **Tier 3** (เจ้าของธุรกิจ/ทั่วไป), **Tier 2** (นักพัฒนา/ดีไซเนอร์), **Tier 1** (Architect) |
| **6. Mermaid Unicode Guardian** | เอกสารและแผนภาพรองรับภาษาไทย 100% ไม่พัง ไม่มีตาราง/ลูกศร ASCII |
| **7. Clean Markdown Export** | บันทึก Blueprint เป็น `.md` UTF-8 สะอาดที่ `output/` พร้อมใช้งานต่อได้ทันที |
| **8. Zero-Test by Default** | ไม่แอบสร้างหรือรัน Unit Test เปลือง Token เอง (เปิดใช้เฉพาะเมื่อคุณสั่งคำว่า `write test` / `run tests` / `เขียนเทส` / `รันเทส`) |

---

## 9. ภาคผนวก: คำสั่ง Harness CLI สำหรับคุมงานเชิงลึก

เหมาะสำหรับเวลาต้องการรันตรวจอัตโนมัติ, แชร์ Blueprint เป็นไฟล์, หรือคุมงานแบบทีม Multi-Agent (**Python 3.11+ Standard Library ล้วน ไม่ต้อง `pip install`**):

```powershell
# 1. ดูรายการ Vibe Archetypes ทั้ง 10 แบบ
python -m harness.cli catalog

# 2. ส่งออก Vibe Blueprint (รองรับ Vibe Mixing ด้วย --palette-from)
python -m harness.cli route `
  --brand "Sora Botanicals" `
  --brief "สกินแคร์ธรรมชาติ ออร์แกนิก แนวสปา สงบ ผ่อนคลาย โทนสีครีมและเขียวเซจ" `
  --palette-from 07-nocturne `
  --export

# 3. เสกโปรเจกต์เริ่มต้นพร้อมรันทันทีใน sites/<slug>/ (WCAG/SEO ครบ)
python -m harness.cli scaffold `
  --site-slug sora-botanicals `
  --brand "Sora Botanicals" `
  --archetype 05-aether `
  --palette-from 07-nocturne

# 4. เริ่มงานด้วย Vibe Mode Preset (--mode explore | build | ship) และระบุรอบ (1-4)
python -m harness.cli --mode explore init --task-id LP-001 --title "Explore Hero" --archetype 05-aether --palette-from 07-nocturne --round 1 --site-slug sora-botanicals

# 5. สร้าง Prompt ตามรอบ Vibe Coding Loop
python -m harness.cli build-prompt --round 2 --output output\current_prompt.md

# 6. ตรวจคุณภาพเว็บใน sites/<slug>/ (Security, SEO, WCAG 2.2 AA, De-Slop v2, Motion Perf, Deps)
python -m harness.cli audit-page --path sites\sora-botanicals

# 7. ตรวจเอกสาร Markdown (ASCII ban, Mermaid Unicode, Clean File Gate)
python -m harness.cli audit-doc --path README.md --check-clean-gate

# 8. รันชุดตรวจสอบ Benchmark & Cache Telemetry (ไม่เสีย API Token)
powershell -ExecutionPolicy Bypass -File scripts\run_harness.ps1 -Mode all
```

### สรุปคำสั่ง CLI ทั้งหมด

| คำสั่ง | หน้าที่ |
| :--- | :--- |
| `catalog` | แสดง 10 Archetypes พร้อมชุดสีหลัก |
| `route` | จับคู่ Brief กับ Archetype รองรับ Vibe Mixing (`--brand`, `--brief`, `--archetype`, `--palette-from`, `--tier 1\|2\|3`, `--stack`, `--export`, `--json`) |
| `scaffold` | เสกชุดไฟล์เริ่มต้นพร้อมรันที่ `sites/<slug>/` (`DESIGN.md`, `index.html`, `src/tokens.css`, `src/styles.css`, `package.json`) พร้อมตรวจ `audit-page` อัตโนมัติ |
| `init` | เริ่มต้นงานใน State Machine (`stack.json`) รองรับ `--mode explore\|build\|ship`, `--palette-from`, `--round 1\|2\|3\|4`, `--site-slug` |
| `status` | ดูสถานะงานปัจจุบัน งบ Token/Cost และจำนวน retries |
| `build-prompt` | สร้าง JIT Prompt ตามรอบ Vibe (`--round 1\|2\|3\|4`) พร้อมกฎ Incremental Vibe Edit |
| `transition` | ส่ง JSON Structured Output เพื่อเปลี่ยนสถานะงาน (`push_task`, `complete`, `submit_review`, `pop_task`) |
| `verify` | ตรวจไฟล์ Artifacts จริง (syntax, Mermaid, ASCII ban, Red Flags) |
| `audit-page` | ตรวจ Static เว็บครบ 6 แกน: Security, SEO (รวม single `<h1>`), A11y (รวม empty `<button>`), De-Slop v2 (purple cliché), Motion Compositor (`top/left/width/height`), และ Deps |
| `audit-doc` | ตรวจเอกสาร `.md` (`--heal` ซ่อม Mermaid อัตโนมัติ, `--check-clean-gate` กันข้อความ PDF หลุด) |
| `cache-stats` | ดูสถิติความเร็วและ Hit Ratio ของ L1/L2 Cache |
| `inspect-stack` | ดูข้อมูล `stack.json` และประวัติ `VerificationReceipt` ทั้งหมด |

---

## 10. โครงสร้างโฟลเดอร์ & การแก้ปัญหาที่พบบ่อย

### โครงสร้างโฟลเดอร์

| Path | หน้าที่ |
| :--- | :--- |
| `README.md` | คู่มือ Vibe Design & Vibe Coding ฉบับนี้ |
| `AGENTS.md` | กฎเหล็กการกำกับดูแล 8 มาตรฐาน, 5 บทบาท และตาราง 18 Skills |
| `prompts/awesome_frontend/` | Prompt ต้นฉบับทั้ง 10 Vibes (`01-void.md` ถึง `10-synapse.md`) + `ATTRIBUTION.md` |
| `.agents/skills/` | คลังทักษะ 18 ชุด (`landing-page-architect`, `TeamAgents` 5 ชุด, `antigravity-awesome-skills` 12 ชุด) |
| `harness/` | Core Engine (Router, Auditor, Cache, State Machine, Red Flag, Grounding Oracle, CLI) |
| `evals/` | สคริปต์ประเมิน Benchmark และวัดความเร็วแคช |
| `docs/` | เอกสารสถาปัตยกรรม (`landing-page-harness.md`) และนโยบาย Zero-Test (`unittest-policy.md`) |
| `scripts/run_harness.ps1` | สคริปต์ Automation สำหรับ Windows PowerShell |
| `sites/` | พื้นที่เก็บ Landing Page แต่ละโปรเจกต์แยกตาม `<slug>` |
| `output/` | Blueprint และรายงานที่ส่งออกเป็น UTF-8 Markdown สะอาด |
| `cache/` | ฐานข้อมูล L2 SQLite WAL (`landing_page_harness.db`) |

### แก้ปัญหาที่พบบ่อย

| ปัญหา | วิธีแก้ |
| :--- | :--- |
| **ภาษาไทยเพี้ยนใน PowerShell** | รัน `[Console]::OutputEncoding = [Text.Encoding]::UTF8` ก่อนใช้ CLI |
| **คำสั่ง `route` ขึ้น `BLOCKED`** | ลบ secret/API key จริง หรือข้อความเสี่ยง (phishing / การันตีผลกำไร 100%) ออกจาก Brief |
| **`audit-doc` ฟ้อง Mermaid หรือ ASCII** | รัน `python -m harness.cli audit-doc --path <file> --heal` และใช้ Markdown table แทนตาราง ASCII |
| **อยากล้าง Blueprint เก่าในแคช** | ลบ `cache/landing_page_harness.db` แล้วรันใหม่ (ระบบสร้าง DB ใหม่อัตโนมัติ) |
| **ต้องการดูรายการ Skill ทั้ง 18 ตัว** | ดูตาราง Activation Matrix ฉบับเต็มใน [AGENTS.md](AGENTS.md) |

---

## แหล่งอ้างอิง (Attribution)

- 10 Vibe Archetypes & Creative Frontend Prompts: [ohmiler/awesome-frontend-prompts](https://github.com/ohmiler/awesome-frontend-prompts) ([ATTRIBUTION.md](prompts/awesome_frontend/ATTRIBUTION.md))
- Governance, State Machine & Core Engineering Skills: `C:\Ai_code\TeamAgents`
- Specialist Design, Motion, Copy, CRO, SEO & A11y Skills: `C:\ai_skills\antigravity-awesome-skills`
- Production Standards Framework: `C:\Ai_code\HarnessMaster`
