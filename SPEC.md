# SPEC — KẸO CHÚA RÁC RƯỞI · TẬP 1: VIÊN KẸO CỦA CHÚA (Chương 1–3)

Director's brief. Numeric on purpose; change it only with a reason in REVIEW.md.

## GOAL

The viewer feels the cold of a city where human lives are rationed by the litre of air — then feels
the hot, wrong hunger of the boy the machine could not measure — and ends wanting Tập 2 the way
Tần Vũ wants to eat.

## OUTPUT

- HyperFrames, **1920 × 1080, 24 fps, 16:9**, H.264 + AAC.
- Runtime **≈ 22–26 minutes** (exact length = `duration` in `script/timeline.json`; TTS is the clock).
- Structure: root `index.html` → 3 chapter sub-compositions (`compositions/ch01.html`, `ch02.html`,
  `ch03.html`) + `compositions/captions.html` (one caption group per non-hero line) + all audio in root.
- 41 shots (15 + 14 + 12), 142 Vietnamese voice-over lines (edge-tts neural, pitched per role),
  134 caption groups, 8 hero lines rendered as in-shot kinetic typography (no caption pill),
  18 SFX cues, 3 procedural score beds (one per chapter).

## TIME

- **The voice-over is the clock.** Every cue is a chapter-local time from `script/chNN.json`
  (`shots[].start`, `lines[].start/end/duration`), rounded to 1/24 s = 0.0417 s.
- Type lands **on or 0.08–0.14 s before** the spoken cue; impact SFX/visual accents land at `line.start`
  (or up to 0.08 s early). Never reveal a word after it is said.
- Minimum on-screen read time for a label: 0.5 s + 0.3 s per word. Anything shorter becomes a flash
  accent (0.2–0.35 s in, hold, 0.25 s out) and is decorative, not information.

## LOOK

| Token | Value | Use |
|---|---|---|
| ground | `#05080A` | base fill, dip-to-black, scrims |
| ink | `#EDE6D6` | primary type (warm parchment white) |
| steel | `#7FD6D9` | cold system/data accent, hairline rules |
| deep teal | `#3A6B72` | secondary cold fills, small labels |
| amber | `#FFAE3B` → `#FF7A1A` | candy, Tần Vũ's hunger, warm hero words |
| blood | `#C21E2A` | violence, F-rank stamp, alarms |
| crack purple | `#8B4DFF` | dome crack / demon eye only |
| safe green | `#5FE08A` | the word "AN TOÀN" on the calendar only (irony) |
| slate | `#9FB4BA` | secondary labels |

- **Display**: `Anton` 400, uppercase, tracking `0.01em`, line-height `0.92–0.96`.
  Sizes: film title 220–260 px; chapter card title 116–150 px; hero statements 128–210 px;
  section words 72–120 px.
- **Body** (in-shot supporting type): `Be Vietnam Pro` 600, 36–44 px, line-height 1.32; 400 at 28–32 px
  minimum. No text under 28 px except `data-layout-ignore` decor.
- **Labels / HUD**: `Oswald` 700 or 500, uppercase, tracking `0.16–0.2em`, 26–34 px.
- **Photography**: `assets/img/<id>.jpg` are 1920 × 1080 dark cinematic stills (teal-gray haze, deep
  shadows, film grain already baked). Always full-bleed inside a `.chNN-cam` wrapper at 106 % size so
  camera moves never show edges. Grade in-scene with gradient veils (`rgba(5,8,10,.x)`, amber/teal/blood
  tints ≤ 0.20 opacity). **No CSS `filter: blur()` on the images** (slow); use gradient veils.
- **Texture overlay (persistent, per chapter)**: top scrim (≤ 0.72 at top edge, gone by 26 %),
  bottom scrim (0 at 58 % → 0.88 at bottom, protects captions), radial vignette (0 at centre → 0.72 at
  corners), SVG film grain at opacity **0.07** (`mix-blend-mode: overlay`) with slow 4 s stepped drift.
- **Safe areas**: all key type inside x 96–1824; hero/display type inside y 54–810 so the caption band
  (y ≈ 858–1030, x 150–1770) never collides with it. Bottom 210 px of every shot belongs to captions
  unless the line is hero (no pill) or the shot is a card.

## MOTION

- Each shot has **one hero camera move** across the whole shot (Ken-Burns scale `1.05–1.06 → 1.13–1.16`
  with a small x/y drift in the direction of the composition) on `.chNN-cam`.
- Secondary moves are typographic reveals, hairline draws, pulses, gradient breathe, vignette dips —
  starting at line cues, with `power3.out` / `power2.out` for entrances (0.32–0.55 s).
- **Nothing sits still for more than 4 s**: every shot longer than ~8 s gets one mid-shot accent (a second
  push, a flash, a word landing, a colour pulse) tied to a line.
- Fast accents (hits, slams, stamps): 0.16–0.3 s in with `power4.out` / `expo.out`, optional 1–2 frame
  opacity flash (`gsap.set` opacity 1 → tween to 0). Never tween `display`/`visibility`/`autoAlpha`.
- Kinetic hero lines: words or lines rise in from `y: 26–60, opacity: 0` (or `clip-path` wipe) staggered
  0.05–0.09 s, landing on the phrase that speaks them; hold readable; exit with `y: -18, opacity: 0` or
  let the next shot cut over them. A hero line's type must be fully readable by the end of its `end`
  time and stay at least 0.2 s after it.
- Camera shake (impacts): at most 3 finite keyframes on `.chNN-cam` or a wrapper's `x/y` (±6–12 px over
  0.28 s) — never `repeat: -1`.

## SHOTS (director's beats)

### CH01 — VIÊN KẸO CỦA CHÚA VÀ CHIẾC LỒNG KÍNH (15 shots)

1. `c01_s01` — Khu Vành Đai, night, four kids at the wall. Slow push-in. Label top-left
   `KHU VÀNH ĐAI · SIÊU THÀNH HOA HẠ SỐ 4` + `2296 — MƯỜI MỘT NĂM TRƯỚC`; the dare line lands as a
   small hard quote `"VỀ BÚ MẸ ĐI!"`; the boy crawling toward the wall.
2. `c01_s02` — the amber candy in the wet dark. Breathing amber glow (tween a radial amber gradient
   layer's opacity/scale 1.0 ↔ 1.4), faint concentric pulse rings on `heartbeat` timing. Label
   `VẬT THỂ KHÔNG XÁC ĐỊNH`; statement `LÀ MỘT VIÊN KẸO.` when said. Ends with amber wash as he eats it.
3. `c01_s03` — collapse / burning. `ỰC.` full-frame flash on the one-word line; `KHÔNG NGỌT.` /
   `CHỈ THẤY NÓNG.` as two stacked lines synced to the second line; subtle camera shake at "ngã vật
   xuống"; whisper-air SFX; amber veins overlay (radial amber glow, screen blend ≤ 0.22) pulsing.
4. `c01_title` — **title card, 7.0 s** over `ch01_07_megacity` (dimmed to ~55 % by ground scrim,
   slow push 1.06 → 1.14). Choreography: hairline draws (0.0–0.5 s) → `KẸO CHÚA` / `RÁC RƯỞI`
   (Anton, ~230 px, two lines, staggered rise 0.5–1.25 s; amber for `KẸO` is allowed) → label
   `TẬP 1` (amber, Oswald 700, tracked) + line `VIÊN KẸO CỦA CHÚA VÀ CHIẾC LỒNG KÍNH` (Be Vietnam Pro
   600 / Oswald, ~44 px) at 1.6–2.4 s → subtle amber ember breathing in the dome sky → dip out 6.3–7.0 s.
5. `c01_s04` — 2307 wake-up. Label top-left `15 · 09 · 2307` / `KHU D (HẠ LƯU) · SIÊU THÀNH HOA HẠ SỐ 4`;
   slow push-in; final line `LẠI LÀ GIẤC MƠ ĐÓ.` lands at its spoken cue.
6. `c01_s05` — the mirror. Type on the right or beside the head: `MƯỜI TÁM TUỔI` label + big
   `PHÂN ĐỊNH` (the day that sorts everyone); the dialogue line `Hôm nay là ngày Phân Định.` as a
   quoted line; last narration as body type. Keep the face unobstructed.
7. `c01_s06` — ration tube + calendar. Label `DINH DƯỠNG TỔNG HỢP` / `VỊ TÁO NHÂN TẠO — CẤP CHO CƯ DÂN KHU D`;
   Lão Hắc's call lands as quote `TẦN VŨ! MÀY ĐI CHƯA? TRỄ RỒI!`; the calendar verdict: green blinking
   `AN TOÀN` (safe green, flicker via 3 finite opacity steps) with `VÒM NĂNG LƯỢNG: ỔN ĐỊNH` caption-like
   label above it; final line `...NHƯ MỘT LỜI MỈA MAI.` as body type.
8. `c01_s07` — the megacity under the dome. Slow lateral drone drift (x −1.4 % → +1.2 %, scale 1.08 →
   1.03 or push 1.06 → 1.14). Labels `VÒM LÁ CHẮN` (near dome) and `HỌC VIỆN BẮC ĐẠI` (lower third of
   the skyline, above caption band) with thin leader rules; second line: `GIỮA KHU B VÀ KHU A` label.
9. `c01_s08` — the courtyard crowd. On line 2 reveal a two-column comparison: left `KHU A` — `XE BAY
   RIÊNG · GIÁP NANO · ÁNH MẮT NGẠO NGHỄ`; right `KHU D` — `ĐI BỘ · ĐỒNG PHỤC SỜN CŨ · CO CỤM`.
   Amber rule for Khu D, steel rule for Khu A.
10. `c01_s09` — Lão Hắc's wish + the black-uniform overseers. Label `THANH TRA GIÁM SÁT` locking onto the
    black uniforms; roll-call plate: Oswald `SBD` + Anton `4099` + `TẦN VŨ` landing at the speaker cue;
    Lão Hắc's `Chúc may mắn, người anh em.` small quote.
11. `c01_s10` — the glass chamber and the examiner. Examiner quote `BƯỚC VÀO. THẢ LỎNG. KHÔNG KHÁNG CỰ.`
    as three stacked lines landing on the sentence; label `KÍCH THÍCH TỐ` + `ÁP LỰC TỪ TRƯỜNG ↑`
    around the gas line; final `ĐAU.` huge on the last line (amber-white flash), leading into s11.
12. `c01_s11` — inside the chamber, cells eating the pressure. Two statement lines synced to narration:
    `TẾ BÀO KHÔNG PHÓNG NĂNG LƯỢNG.` (ink) → `CHÚNG ĂN LẤY ÁP LỰC.` (amber). Small technical readouts
    (Oswald, slate): `NĂNG LƯỢNG PHÁT RA — 0`, `MẬT ĐỘ XƯƠNG SƯỜN ×2`, `OXY HÓA — TỐI ĐA` appearing at
    their cues; final line `NUỐT NGƯỢC MÁU.` as body type; subtle amber radial pulse low in frame.
13. `c01_s12` — the verdict. Three results revealed on line 2's description, one by one:
    `NĂNG LƯỢNG GIẢI PHÓNG` — `0`; `NGUYÊN TỐ TƯƠNG THÍCH` — `KHÔNG`; `CHỈ SỐ TINH THẦN` — `BÌNH THƯỜNG`.
    On line 3: `DỊ NĂNG`: `CƯỜNG HÓA CƠ BẮP SƠ CẤP (BIẾN DỊ ẨN)` and a rubber-stamp **`CẤP F`** in blood
    red (Anton ~200 px, border 6 px blood, rotated −6°, stamped with scale 2.2 → 1 and a 1-frame flash);
    then `TIỀM NĂNG: 0` in blood; `KẾ TIẾP!` snaps in on the examiner's line. Dim the image behind the
    data plate (a left-anchored gradient panel, not a rounded card).
14. `c01_s13` — the mockery → the hunger → **hero line `CHÚNG TA LÀ GIA SÚC.`**
    Beats 1–4 (lines 1–4): `CẤP F?` quote + `PHẾ VẬT.` slam from the crowd, Tần Vũ's hand raising to
    stop Lão Hắc. Beats 5–6: technical amber plate `XƯƠNG SƯỜN — CỨNG GẤP ĐÔI` then slow push and a
    desaturating teal veil as the world "slows down". Beat 7 (`l07`, hero, no caption): frame empties of
    labels; `CHÚNG TA` rises first, `LÀ GIA SÚC.` lands huge (Anton 200–230 px, ink with `GIA SÚC` in
    amber or blood), staggered word-by-word on the spoken words, amber hairline drawing under it;
    camera pushes from 1.10 → 1.20; hold to shot end. This is the chapter's poster frame.
15. `c01_s14` — the dome cracks. Cold blue slowly eaten by purple from the top; alarm bars;
    `CẢNH BÁO` (blood, Anton ~120 px) flickers twice; system line as terminal text in red/steel on a
    dark band; the crack "eye" gets a purple radial glow breathing in; final narration
    `LẦN NÀY... NÓ MUỐN CẬU ĂN THỊT.` as kinetic type with `ĂN THỊT.` in amber behind/over the crimson
    sky; hard dip to black in the last 0.5 s.

### CH02 — THỨ TỰ ƯU TIÊN VÀ CÁI GIÁ CỦA SỰ SINH TỒN (14 shots)

1. `c02_card` — **chapter card 4.6 s** over `ch02_01_beasts_rain` (dimmed). Left-aligned block x=140:
   label `CHƯƠNG 02` (amber, Oswald) → Anton title in two/three lines
   `THỨ TỰ ƯU TIÊN` / `VÀ CÁI GIÁ` / `CỦA SỰ SINH TỒN`, 118–140 px, staggered rise 0.35–1.1 s, hairline
   draw, hold, dip out 4.15–4.6 s.
2. `c02_s01` — thirty seconds later, Huyết Dực Thú rain down. `30 GIÂY SAU.` huge (Anton ~170 px, ink
   with `GIÂY` amber) slams at 0.2 s; label `HUYẾT DỰC THÚ` + `QUÁI VẬT HẠ CẤP · DƠI–THẰN LẰN · SẢI CÁNH 2 M`
   appear on line 2; `TIẾNG HÉT ĐẦU TIÊN.` small blood-red type at line 3; slight speed-lines veil
   (diagonal dark-red gradient streaks, opacity ≤ 0.14).
3. `c02_s02` — the courtyard breaks. `KHU D VỠ TRẬN.` on cue; `CỬA KHU AN TOÀN TRUNG TÂM — ĐÃ ĐÓNG`
   as a cold steel label with a small lock rule (drawn rectangle, no icon font); Lão Hắc's `CHẠY! VÀO
   HẦM TRÚ ẨN!` as a fast quote; handheld-like micro shake on the scream.
4. `c02_s03` — Khu A behind their private shield. Hero line `THỨ TỰ ƯU TIÊN` (Anton ~190 px, steel-white,
   `ƯU TIÊN` in amber) lands on `l02`; last line `MẠNG SỐNG CŨNG ĐƯỢC PHÂN LÔ BÁN NỀN.` as body type.
   The image already splits the frame — keep type in the top 60 % so both sides stay readable.
5. `c02_s04` — the claw. `KÉTTT!` flash (blood/ink) at line 1; `CÚI XUỐNG!` huge amber-white slam at
   the instinct cue; `PHẬP!` + camera jolt (x +10 → −7 → 0 over 0.3 s) at line 2; last line body type
   about the acidic drool. Fast, brutal, short shot.
6. `c02_s05` — the choice. `BỎ CHẠY — SẼ SỐNG.` as a cold, quiet line at line 1; `CẬU LAO TỚI.` big
   (ink + amber hairline) on line 3; slow push-in that accelerates at the end (two tweens).
7. `c02_s06` — the arm breaks. `RẮC!` (Anton ~200 px, blood, 6° rotation, flash) → `TAY TRÁI — GÃY GẬP.`
   → `ÁP LỰC: NGÀN CÂN.` → on line 3 a system readout block: `TÁC NHÂN: CHẤN THƯƠNG NGHIÊM TRỌNG +
   ĐE DỌA SINH MẠNG` / `CƠ CHẾ: TỐI ƯU HÓA CỤC BỘ`. Dark red veil pulse + shake at `RẮC!`.
8. `c02_s07` — bone evolution. Amber "lava" overlay: a radial amber gradient at low opacity pulsing
   (opacity 0.10 ↔ 0.24, 3 beats) over the image; readouts: `TỦY XƯƠNG — SÔI SỤC`, `TÁI CẤU TRÚC →
   XƯƠNG THÚ SĂN MỒI`, `NĂNG LƯỢNG DỰ TRỮ: CẠN` each landing on its narration chunk; `ĐÓI.` (amber,
   Anton ~150 px) at the end.
9. `c02_s08` — the kill. Kinetic action: `GHIM.` on the rebar line; `ĐÂM.` on the eye-stab; `PHỤT!`
   flash + shake on the blood line; then `MÁU QUÁI VẬT` / `= NƯỚC THÁNH GIỮA SA MẠC.` (two lines, the
   second in amber) on line 6; final line as body type about the mutant arm. Keep words to the upper
   half; the image is busy.
10. `c02_s09` — after the kill. Lão Hắc's stunned quote `MÀY GIẾT NÓ RỒI? VỚI DỊ NĂNG CẤP F?` as a
    ragged quote; `ĐÓI.` whisper as a small amber pulse text near Tần Vũ; system voice `CỔNG C-3 ĐÃ MỞ.`
    in steel Oswald with a scanline sweep; final line body type.
11. `c02_s10` — the gate. Label `HUY HIỆU: ĐỘI CỜ ĐỎ` (steel) pointing at the armband side; quote
    `ĐỦ NGƯỜI RỒI. ĐỢI CHUYẾN SAU.`; Lão Hắc `BÊN TRONG CÒN RỘNG MÀ!`; the killer sentence split into
    two reveals: `HỆ THỐNG LỌC KHÍ CHỈ ĐỦ CHO 50 NGƯỜI.` then a hard `CÚT!` (Anton ~240 px, blood, full
    flash + 2-frame white flash) — the chapter's most hateful word.
12. `c02_s11` — eyes through the closing gate. Slow push onto the eyes (1.06 → 1.18). On line 1 body
    type `MỘT CÁI NHÌN KHÔNG CẢM XÚC — ĐEN ĐẶC NHƯ VỰC THẲM.`; line 2 hero echo: `CẬU GHI NHỚ KHUÔN
    MẶT ĐÓ.` as a cold statement with the last two words in amber; line 3 `RẦM!` + camera jolt; final
    line body type about wings getting closer.
13. `c02_s12` — turning to face the horde. Lão Hắc's dread line as a small shaking quote; then hero line
    `KHÔNG CHẾT ĐƯỢC.` / `ÍT NHẤT LÀ CHƯA PHẢI BÂY GIỜ.` (Anton, first line ink, second line amber,
    ~150 px) on `l03`; last line `THỨC ĂN ĐANG BAY TỚI RẤT NHIỀU.` as amber body type on cue. Camera
    pulls back slowly then eases in.
14. `c02_s13` — the heart. Slow push on the heart; label `TRÁI TIM — VẪN CÒN ẤM NÓNG`; final narration
    as the closing statement, large (Anton 110–130 px): `VẬY THÌ...` / `SỐNG THEO CÁCH CỦA LOÀI THÚ.`
    with `LOÀI THÚ` amber, landing word-by-word, holding to shot end; dip to black 0.6 s.

### CH03 — SỰ KHÁC BIỆT GIỮA CON NGƯỜI VÀ QUÁI VẬT (12 shots)

1. `c03_card` — **chapter card 4.6 s** over `ch03_01_face_down` (dimmed). Same system as `c02_card`:
   `CHƯƠNG 03` → `SỰ KHÁC BIỆT` / `GIỮA CON NGƯỜI` / `VÀ QUÁI VẬT`, 118–140 px.
2. `c03_s01` — five minutes in. `5 PHÚT SAU.` timestamp; `XOẸT!` slash flash at line 2; `BA CON.` big
   on line 3 (the tally: three dead beasts) + small `2 TỪ TRÁI TIM · 1 TỪ SỨC NGƯỜI`; line 4 body type
   about the pack and Lão Hắc unconscious.
3. `c03_s02` — five beasts close in. Hero `ĐẾN ĐÂY...` (Anton ~210 px, quiet, centered-left, drawn
   with 0.08 s stagger and slow tracking) on `l03`; lines 1, 2, 4, 5 as body type / labels; `CHƯA KỊP
   ĐẬP NÁT NÓ.` in blood-amber on line 4's end. Slow push-in, almost still — the calm before.
4. `c03_s03` — the jaws stop. Line 1 as body type; line 2 `HÀM RĂNG DỪNG LẠI — CÁCH CỔ HỌNG MỘT ĐỐT
   TAY.` tiny? no — label-style; line 3: `KHÔNG GIAN NẶNG GẤP TRĂM LẦN.` big with `× 100` in Anton
   huge, steel-white; camera motion slows to a crawl (ease `power4.out`, scale 1.06 → 1.09 only).
5. `c03_s04` — the swarm crushed. `RẮC... RẮC... BỤP!` stuttered kinetic words (three impacts);
   `KHÔNG AI CHẠM VÀO NÓ.` cold statement on line 2; lines about the invisible hand; on line 4 a
   hush: dim everything, label `CỔNG DỊCH CHUYỂN`; blood-red rain overlay at low opacity.
6. `c03_s05` — Mộ Dung Thiên. Name reveal: `MỘ DUNG THIÊN` (Anton 170–200 px, ink-ivory, wide tracking)
   with labels `HIỆU TRƯỞNG BẮC ĐẠI` and `DỊ NĂNG SƯ — CẤP ĐẠI TƯỚNG`; his line `QUÉT DỌN SẠCH SẼ.
   KIỂM TRA KHE NỨT TRÊN VÒM.` as quoted type on cue; closing narration `CHỈ CẦN HIỆN DIỆN.` as large
   steel-white type. Slow, weighty push-in.
7. `c03_s06` — the teachers' shock. Data plate (left gradient panel): `SBD 4099` / `TẦN VŨ` /
   `DỊ NĂNG: CƯỜNG HÓA CƠ BẮP` / `CẤP F` (blood); gv_nu quote `TRỜI Ạ... NÓ ĐÃ LÀM GÌ VẬY?`;
   gv_lua's key words `BA CON QUÁI VẬT` + `TÁC ĐỘNG VẬT LÝ THUẦN TÚY` land as two hard lines.
8. `c03_s07` — the knee. `TUYỆT ĐỐI KHÔNG KHIÊU KHÍCH.` in amber at line 1; `QUỲ MỘT GỐI.` drops in
   with y −40 and a camera downward drift at line 3; Mộ Dung Thiên's question `NGƯƠI ĐÃ ĂN NÓ?` huge
   ivory on line 4; slow pressure push-in (the air thickens: a dark teal veil rising).
9. `c03_s08` — `ĐỂ SỐNG.` Beats: `ĐỂ SỐNG.` hero (Anton ~220 px, amber, lands on l02, holds);
   labels `CẤM KỴ: ĂN THỊT QUÁI VẬT` → `HẬU QUẢ: PHÁT ĐIÊN — HOẶC ĐỘT TỬ.`; his eyes "xuyên qua xương
   tủy" beat; then hero `HỪM. THÚ VỊ.` (Anton ~200 px, ivory, stamped on l05 with a tiny emphatic
   scale pop). Very slow push-in on his face.
10. `c03_s09` — the sentence. Line 1 `Ông phất tay. Áp lực biến mất.` small; his order as quote
    `THU DỌN ĐI. ĐƯA THẰNG NHÓC NÀY VÀ BẠN NÓ VÀO TRẠM Y TẾ ĐẶC BIỆT.`; line 3 small; then the hero
    `l04` rendered as full kinetic type (it has no caption): break into
    `CẤP F SAO?` → `LÃO LÝ, CÁI MÁY CỦA ÔNG NÊN VỨT ĐI ĐƯỢC RỒI.` → `HOẶC LÀ... THẰNG NHÓC NÀY KHÔNG
    CÒN LÀ "NGƯỜI"` / `THEO ĐỊNH NGHĨA CỦA CÁI MÁY ĐÓ NỮA.` — Anton 92–128 px, ivory with `KHÔNG CÒN
    LÀ "NGƯỜI"` in amber; lines land on the sentence's spoken chunks (use evenly spaced times across
    its start→end), hold to shot end; camera watches the white robe walk away.
11. `c03_s10` — limits and the whisper. First lines body type/label `TRẠM Y TẾ ĐẶC BIỆT`; then hero
    `l03` (no caption): `NGUY HIỂM...` / `CẦN MẠNH HƠN...` / `CẦN ĂN NHIỀU HƠN...` creeping out of a
    dark frame (Oswald 500 wide-tracked, 44–64 px, amber→blood, letter-spacing tweening wider,
    staggered 0.14 s, low opacity pulse); final narration `CÁI GIÁ CỦA TIẾN HÓA` / `KHÔNG CHỈ LÀ ĐAU
    ĐỚN...` as statement type above the caption band (Anton 84–104 px, `NHÂN TÍNH` in amber at the
    very end). Slow push to black at the end.
12. `c03_end` — **end card 10.0 s** over `ch03_11_amber_eyes` (slow push 1.04 → 1.12 on the eyes).
    `HẾT TẬP 1` (Oswald label, amber tracked) → `KẸO CHÚA` / `RÁC RƯỞI` (Anton ~150 px) → hairline →
    `TẬP 2` (amber) `QUY LUẬT CỦA CON ĐỒI VÀ KẺ GỬI` → final small line `VIÊN KẸO VẪN ĐANG ĐÓI.`
    (Be Vietnam Pro 600, 38 px) at ~6 s; hold; fade to ground 9.3–10.0 s.

## BANNED

- Default AI title-card look: blue/purple gradient text, 3 centered stacked cards, emoji, icon rows,
  glassmorphism rounded boxes, glowing HUD frames, floating particle decoration, corner brackets/tech
  ornaments that mean nothing, text over a busy photo with no scrim.
- CSS `transform` on any element GSAP animates (put start transforms in `fromTo` vars); animating
  `display` / `visibility` / `autoAlpha` on clips; animating the `.clip` element itself (animate children).
- `repeat: -1`, `Date.now()`, `Math.random()`, network fetches, new fonts/images, any `<audio>`/`<video>`,
  any `<script>` that does not belong to the single paused timeline, `tl.play()`.
- Text under 28 px that is not `data-layout-ignore`; essential text in the bottom caption band
  (y > 840) during captioned lines; essential type outside x 96–1824 / y 54–1026.
- More than 3 simultaneous animated accents; a shot with no motion for 4 s; an entrance easing
  `bounce`/`elastic`.

## QA

1. `python scripts/validate_chapter.py ch01` → PASS (structural contract: template, ids, clip timings =
   `script/chNN.json`, registered timeline, banned tokens, selectors exist).
2. `npx -y hyperframes@0.10.46 check` → 0 errors for the assembled film.
3. `npx -y hyperframes@0.10.46 snapshot --at …` for every card + hero frame + one captioned frame per
   shot; reviewed against this SPEC; fixes logged in `REVIEW.md`.
4. Final: `npx -y hyperframes@0.10.46 render --quality delivery -o out/keo-chua-tap1.mp4` on GitHub
   Actions (ubuntu-latest, Node 22/24, ffmpeg) with artifacts uploaded.
