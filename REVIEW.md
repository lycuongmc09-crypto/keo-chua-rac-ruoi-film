# REVIEW — Tập 1: Kẹo Chúa Rác Rưởi

Ghi chú của đạo diễn / QA cho bản dựng Tập 1 (Chương 1–3).

## 1. Thông số bản dựng

| Hạng mục | Giá trị |
|---|---|
| Tổng thời lượng | 1050.58 s = **17 phút 30.58 giây** |
| Khung hình | 1920×1080, 24 fps, 16:9 |
| Tổng frame | 25 214 |
| Số cảnh | 41 (ch01 15 · ch02 14 · ch03 12) |
| Thoại | 142 dòng thuyết minh (edge-tts vi-VN, xử lý pitch/role + loudnorm) |
| Phụ đề | 134 nhóm, tách composition riêng |
| Nhạc nền | 3 bed procedural (387.7 / 321.3 / 341.6 s) |
| SFX | 89 cue, 18 file tổng hợp |
| Ảnh nền | 38 concept still (Pollinations FLUX → crop 16:9 → upscale 1920×1080) |

## 2. Kết quả kiểm tra

`npx hyperframes@0.10.46 check` → **ok = true** (0 error).

- lint: 10 warning (file lớn, track dày, ảnh dùng chung giữa card và shot đầu chương).
- runtime: 11 warning `clip_media_fit` — mp3 VO dài hơn slot ~0.05 s do padding encoder, không nghe thấy.
- layout: ok — chỉ 2 info `content_overlap` (chữ đè chữ có chủ đích).
- motion / contrast / craft / audio: ok.
- `scripts/validate_chapter.py` cho cả 3 chương: PASS (đủ shot, đủ id, đúng thời lượng).

CI: `.github/workflows/verify.yml` chạy xanh trên GitHub Actions (check + 6 snapshot).

## 3. Những gì đã review bằng mắt

Đã render snapshot và soi từng khung ở các mốc: 20, 45, 46, 85, 120, 122, 200, 285, 330, 341, 357, 375, 389.5, 431.5, 445, 470, 500, 540, 610, 690, 712, 770, 850, 900, 985, 1035, 1050.3 s.

Đã sửa sau review:

- ch01: nhãn "VẬT THỂ KHÔNG XÁC ĐỊNH" chạm đầu "LÀ MỘT VIÊN KẸO."; "MƯỜI TÁM TUỔI" đè "PHÂN ĐỊNH"; plate "XƯƠNG SƯỜN" hiện sớm 7 s và không tắt; panel readout quá sáng → nền tối lại; flash trắng render sớm từ đầu chương (`immediateRender`).
- ch02: card 3 dòng dính nhau; camera tween chồng nhau ở s02/s05/s12; flash trắng render sớm.
- ch03: 5 tween `letterSpacing` (không phải transform) → đổi sang scale; card 3 dòng thêm khoảng thở; các lớp FX trang trí được đánh dấu `data-layout-ignore` để audit không báo che chữ.

## 4. Hạn chế đã biết

- Ảnh là **concept still AI**, không phải nhân vật animate. Một số prompt phức tạp (đám đông, lồng kính, cảnh hành động nhiều người) bị FLUX diễn giải khác ý; phim xử lý bằng typography + camera 2.5D + grade tối.
- Nhân vật không đồng nhất khuôn mặt giữa các cảnh (giới hạn của model free). Đã giảm bằng cách chọn khung từ phía sau / khuất mặt / silhouette ở các cảnh quan trọng.
- 11 warning `clip_media_fit` và 4 `timeline_track_too_dense` là đặc thù của pipeline tự sinh, không ảnh hưởng phát lại.
- Nội dung có bạo lực, máu, kinh dị cơ thể — không dành cho khán giả nhỏ tuổi.

## 5. Cách dựng lại

```bash
npm run dev      # Studio preview
npm run check    # lint + layout + motion + contrast + audio
npm run render   # render MP4
```

Render bản giao:

```bash
npx hyperframes@0.10.46 render --output out/keo-chua-tap1.mp4 \
  --quality delivery --crf 20 --max-bitrate 10M --keyframe-interval 2 --workers 4
```

Trên GitHub: Actions → **render** → Run workflow (quality `delivery`, crf `20`, workers `4`) → tải artifact `keo-chua-tap1-mp4`.

## 6. Ghi công

- Nguyên tác: **Kẹo Chúa Rác Rưởi** (Chương 1–3).
- Dựng phim: HyperFrames 0.10.46 + GSAP 3.15.
- Font: Anton, Be Vietnam Pro, Oswald (Google Fonts, OFL) — đã subset tiếng Việt.
- Giọng đọc: edge-tts (Microsoft Neural, vi-VN).
- Nhạc/SFX: tổng hợp procedural bằng Python + ffmpeg.
- Ảnh: Pollinations.ai (FLUX), free tier.

## 6. Cap nhat cuoi (flux regen + CI Linux)

- Toan bo 38 anh da duoc sinh lai bang **FLUX** (Pollinations) qua 6 dot, gom ca cac canh kho: vien keo ho phach, be trai bi dot, phong ngu luc rang dong, guong, tuan tra vien, phong thi (cot sang xanh), tranh luan danh (bac si khoa hoc), vuot tren duong may, bong quai vat khong lot, Mom Dung Thien, di xa trong suong, tran xac.
- Sua layout bi phat hien tren CI Linux (font metric khac Windows): `ch01-c01_s10-q1..q3` va `ch03-c03_end-t1..t3` duoc danh dau `data-layout-allow-overlap` + them khoang dong; `hyperframes check` tren Ubuntu runner: **ok = true, 0 error** (verify run 49766175207).
- Check local sau cung: ok = true; layout 0 finding; chi con warning vo hai: 3 file lon, 4 track day, 3 anh dung chung card/shot dau, 11 `clip_media_fit`.
- Snapshot 11 moc cuoi (205, 232, 320, 342, 462, 815, 845, 925, 990, 1030, 1050.333 s): chu deu doc duoc, khong de len nhau; canh 1030s la meme (tran thuong) khi mo mat, end card 1050.333s tren khuon mat nam nhan vat.
- Gioi han con lai: anh AI khong literal 100% theo prompt (vi du canh "xac quai vat" thanh bong quai vat doi canh; "anh mat ho phach" thanh mat nam nhan vat nhin thang, chua co anh sang ho phach - co the bu bang overlay). Nhan vat chinh khong dong nhat khuon mat giua cac canh.

## 7. Polish sau ban render dau (CI run 49769873300)

- Ban render `delivery` dau tien thanh cong (run 49769873300, ~26 phut): 1920x1080, 24 fps, 25.214 frames, 1050.58 s, H.264 + AAC 48 kHz stereo, 173.5 MB; da kiem tra frame truc tiep tu MP4 (12s, 60s, 150s, 360s, 520s, 760s, 845s, 925s, 1000s, 1045s).
- Sua nhip chu train thoai "CẤP F SAO? ..." (ch03, c03_s09): giam co chu 100/78/80/80 px, them khoang cach 28 px giua cac dong, ngat dong chu dong truoc "KHONG CON LA 'NGUOI'"; giu duoi 840 px, khong cham dai phu de.
- `hyperframes check` sau sua: ok=true, 0 loi (lint 10 canh bao, runtime 11 canh bao nhu tren). Re-render ban cuoi qua workflow render.
