# KẸO CHÚA RÁC RƯỞI — Tập 1

> **“Sách giáo khoa nói nhân loại đã an toàn. Không. Thế giới này chưa bao giờ an toàn. Và chúng ta không phải công dân… chúng ta là gia súc.”**

Phim ngắn chuyển thể từ tiểu thuyết **Kẹo Chúa Rác Rưởi** — chương 1–3, gộp thành **Tập 1: Viên kẹo của Chúa và chiếc lồng kính**.

| | |
|---|---|
| **Thời lượng** | 17 phút 30 giây |
| **Định dạng** | 1920 × 1080, 24 fps, 16:9 |
| **Thể loại** | Dark cyberpunk / fantasy, 2.5D cinematic |
| **Ngôn ngữ** | Tiếng Việt (thuyết minh + phụ đề) |
| **Công cụ** | [HyperFrames](https://github.com/heygen-com/hyperframes) 0.10.46 + GSAP 3.15 |

## Nội dung

Năm 2307. Siêu Thành Hoa Hạ số 4 nằm dưới một Vòm Lá Chắn đã nứt. Tần Vũ — một thiếu niên Khu D — lớn lên với ký ức về một viên kẹo hổ phách phát sáng mà cậu đã ăn năm bảy tuổi, và cái cảm giác nóng rực vẫn còn trong xương tủy.

Hôm nay là ngày **Phân Định**. Cỗ máy đo dị năng đọc cơ thể cậu: năng lượng 0, nguyên tố không, tinh thần bình thường. Kết luận: **Cấp F**. Nhưng cỗ máy không đo được thứ đang sống trong cậu — thứ chỉ lớn lên khi bị áp lực, bị đau, và bị đói.

Khi Vòm Lá Chắn nứt và bầy Huyết Dực Thú tràn vào trường Bắc Đại, Tần Vũ học được cái giá của việc sống sót: ăn thịt quái vật, ăn cả trái tim còn ấm, và dần đánh đổi nhân tính để tiến hóa.

## Chương

1. **Viên kẹo của Chúa và chiếc lồng kính**
2. **Thứ tự ưu tiên và cái giá của sự sinh tồn**
3. **Sự khác biệt giữa con người và quái vật**

## Cấu trúc dự án

```
index.html                 # composition gốc: 3 chương + phụ đề + toàn bộ audio
compositions/
  ch01.html                # Chương 1 — 15 cảnh
  ch02.html                # Chương 2 — 14 cảnh
  ch03.html                # Chương 3 — 12 cảnh
  captions.html            # 134 nhóm phụ đề
script/
  screenplay.json          # kịch bản: cảnh, thoại, phân vai
  timeline.json            # timeline tuyệt đối của phim
  ch01.json … ch03.json    # timeline cục bộ từng chương (nguồn thời gian duy nhất)
  sfx_cues.json            # 89 điểm đặt hiệu ứng âm thanh
assets/
  img/                     # 38 concept still 1920×1080
  audio/vo/                # 142 dòng thuyết minh
  audio/music/             # 3 score bed
  audio/sfx/               # 18 hiệu ứng tổng hợp
  fonts/                   # Anton, Be Vietnam Pro, Oswald (subset tiếng Việt)
  vendor/gsap.min.js
scripts/                   # pipeline sinh timeline, audio, root, captions
SPEC.md                    # director's brief (look, motion, beats)
docs/CHAPTER_KIT.md        # hợp đồng kỹ thuật cho scene writer
```

## Chạy thử

Yêu cầu: Node 22+ và ffmpeg/ffprobe bản mới (có `silenceremove`, `loudnorm`).

```bash
npm run dev        # preview trong Studio
npm run check      # lint + layout + motion + contrast + audio
npm run render     # render MP4
```

Render bản đầy đủ:

```bash
npx hyperframes@0.10.46 render --output out/keo-chua-tap1.mp4 --quality delivery --crf 20 --workers 4
```

## CI

- `.github/workflows/verify.yml` — `check` + snapshot 6 mốc thời gian, lưu artifact.
- `.github/workflows/render.yml` — render thủ công (`workflow_dispatch`) bản `delivery`, lưu MP4 artifact.

## Ghi chú

- Hình ảnh là **concept still** do AI tạo (Pollinations / FLUX), đã qua crop, upscale và grade. Đây là phim dựng bằng motion graphics + 2.5D camera, không phải hoạt hình nhân vật đầy đủ.
- Nội dung có bạo lực, máu, kinh dị cơ thể.
- Kịch bản gốc: **Kẹo Chúa Rác Rưởi** của tác giả.
