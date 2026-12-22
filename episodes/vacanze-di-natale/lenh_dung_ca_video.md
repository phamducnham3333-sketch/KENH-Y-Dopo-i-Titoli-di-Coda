# Lệnh cho Codex: dựng CẢ VIDEO « Vacanze di Natale » (cảnh 1–189, 00:00 → 18:18.5)

Repo: `phamducnham3333-sketch/KENH-Y-Dopo-i-Titoli-di-Coda`.
- Đầu vào: nhánh `claude/project-thread-eby3rf`, thư mục `episodes/vacanze-di-natale/`.
- Engine, font, storyboard và kiểu dựng: tiếp tục từ bản nháp phần 1 lần 2 của bạn (nhánh `ban-nhap/vacanze-phan1`, commit `45095e4`).
  Chủ kênh đã duyệt kiểu dựng đó. Phần sau (cảnh 56–189) dựng **theo đúng kiểu ấy**: cùng bố cục, chữ, khung ảnh, nền mờ.
- Bản này **không có nhạc nền**: chỉ voice và hiệu ứng âm thanh như bản nháp. Chủ kênh tự thêm nhạc sau.

Mọi tọa độ và cỡ chữ tính trên khung 1920×1080. Bản giao là 1920×1080, 30 fps.

## 1. Đầu vào
- Bảng phân cảnh: **`episodes/vacanze-di-natale/phan_canh_v12.xlsx`** (thay v11), sheet « 1. Phân cảnh ». Cùng cột như v11.
  Mốc thời gian ghi ở dòng đầu mỗi cảnh, đã khớp voice. Không đổi mốc. Cảnh cuối 189 kết thúc 18:18.1, voice dài 18:18.475.
- Ảnh: `episodes/vacanze-di-natale/images/<số cảnh>.<đuôi>`. Nguồn: `images/sources.csv`.
- Bảng cỡ ảnh cho cả tập: **`episodes/vacanze-di-natale/co_anh.csv`** (thay `co_anh_phan1.csv`).
- Voice: `episodes/vacanze-di-natale/audio_local/voice.mp3` (không commit). Phụ đề căn chữ: `voice.srt`.

### Những gì đổi so với v11
- Bớt poster, thay bằng ảnh chính diễn viên gần năm đó. File ảnh đã đổi, cùng tên cảnh:
  98 (ảnh của 79), 108 (của 105), 136 (của 124), 144 (của 146), 145 (của 7), 159 (của 154), 160 (của 155), 162 (của 161), 181 (của 184).
  Chữ trên màn hình ở các cảnh này vẫn là tên phim và năm phim: giữ nguyên.
- Cảnh 84: bìa tiếng Ý « L'uomo di paglia » (nhỏ, 200×280): KHUNG, giữ đúng tỉ lệ.
- Cảnh 89: dùng chung ảnh với cảnh 94.
- Cảnh 149: chữ trên màn hình chỉ còn « «Mi riconoscono per quelle particine» » (bỏ « gennaio 2026 »).
- **Ô Mario Brega ở cảnh 1** dùng `83.jpg` (Brega thời trẻ), không dùng `1c` hay `2c`. Cắt đầu và vai, đủ trán, đủ cằm, co về 480×330.
  Ở cảnh 2, ô Brega vẫn đứng yên với chính ảnh 83.jpg này.

## 2. Sửa nốt phần 1
1. **Cảnh 19 (thẻ BILLO):** mặt Jerry Calà đang bị đẩy sát mép phải, cụt nửa mặt. Cắt lại ảnh 19.jpg chỉ lấy Jerry Calà (theo bảng, ảnh có Jerry Calà và Mara Venier: lấy người đàn ông, áo sơ mi xanh nhạt):
   mặt nằm giữa vùng ảnh 52% bên phải, khoảng 1/3 phía trên, đủ đầu và vai. Nếu không đủ chỗ thì để vùng ảnh nhỏ hơn và lấp phần trống bằng nền mờ của chính ảnh, như các cảnh KHUNG.
2. **Cảnh 44 (bản đồ Bergamo):** đất và biển đang bị đảo (biển tô đen, đất màu be), chấm Bergamo nằm giữa biển.
   Sửa: đất #E8DEC8 85%, biển là nền bê tông tối. Chấm vàng đặt đúng tọa độ Bergamo (45,70° B, 9,67° Đ), trên đất liền, phía bắc nước Ý.
   Kiểm tra bằng cách đặt thêm tạm Roma (41,90° B, 12,50° Đ): Roma phải nằm trên bờ tây nước Ý. Bỏ chấm Roma khi xuất.
3. **Mũi tên « → »** hiện thành ô vuông vì font Atkinson Hyperlegible không có ký tự này. Sửa trong engine: ký tự nào font chính không có thì vẽ bằng font dự phòng có ký tự đó
   (ví dụ DejaVu Sans Bold, cùng cỡ, cùng màu), hoặc vẽ mũi tên bằng hình. Áp dụng cho mọi cảnh có mũi tên: **23, 46, 125, 172**.
   Thêm test: mọi chữ trên màn hình của cả tập không có ký tự nào bị thiếu glyph.
4. **Cảnh 31:** giữ như bản nháp (bản cắt màu từ ảnh 55). Ảnh này được dùng lại một lần, như vậy là được.

## 3. Luật cho cả tập (cảnh 1–189)
- **Đủ mặt người chính.** Vùng cắt không được cắt mất trán, mắt, mũi, miệng hay cằm của người được nói tới.
  Nếu ảnh gốc đã mất mặt sẵn thì ghi vào báo cáo, không tự phóng thêm.
- **Ảnh nhiều người:** cắt hoặc căn vào người ghi trước ở cột « Ảnh » và cột « Chú thích tiếng Việt ». Không chắc là ai thì để cả ảnh và ghi vào báo cáo. Không nhận dạng khuôn mặt.
- **Cỡ ảnh** theo `co_anh.csv`: TRÀN thì phủ kín khung (phóng không quá 1,5 lần), KHUNG thì viền #FFF8E7 4 px, cao tối đa 970, rộng tối đa 1700,
  không phóng quá 2 lần, phần trống lấp bằng chính ảnh đó phóng kín, làm mờ Gaussian khoảng 40 px, sáng 45%. Ảnh nhỏ là bình thường với ảnh cũ: không báo lỗi vì ảnh nhỏ.
- **Ảnh có chữ hoặc logo dính sẵn:** cắt bỏ phần đó, vẫn giữ đủ mặt. Phải xử lý: **101** (logo « Vacanze di Natale » và « I ♥ 80s » ở góc trái),
  **118** (chữ « KARINA HUFF » ở giữa dưới), **140** (dòng quảng cáo ở mép trên, giống cảnh 41). Gặp ảnh khác có chữ hay logo thì làm tương tự và ghi báo cáo.
- **Cảnh 85:** ảnh nhóm, người cần nói tới bị tay che mặt. Để cả ảnh nhóm, không cắt chặt vào người đó.
- **Không có màn chữ trên nền trống**, trừ các dòng có cột Cũ / Mới là « ĐỒ HOẠ ». Phần sau gồm: 82, 109, 110, 129, 150, 151, 163, 167, 177, 178, 187, 188, 189.
  Mọi cảnh có ảnh: ảnh hiện suốt cảnh, chữ nằm trên ảnh.
- **Một kiểu chữ**, đúng như bản nháp phần 1 lần 2:
  nhãn Atkinson Hyperlegible Bold 44 px trên dải #161513 88%. Câu nói Merriweather Italic 48 px, tên người nói 36 px.
  Thẻ diễn viên (mọi dòng « NEL RUOLO DI »): 44 / 88 / 56 px, ảnh 52% bên phải. Màn đồ hoạ câu người kể: Merriweather Italic 56 px.
  Chữ không đè lên mặt. Nếu đè thì chuyển dải chữ sang góc khác.
- **Đồ hoạ phần sau:** 110 dòng thời gian 3 mốc, 177 số 150 đếm lên, 151 nút ISCRIVITI, 188 câu hỏi lớn,
  189 màn kết giữ đủ 20 s. Làm cùng kiểu nền bê tông, màu và font với phần 1.
- **Người đã mất** (sheet « 3. Nhân vật »): mỗi người chỉ có một cảnh tưởng niệm như cảnh 54 của Nicheli, theo dòng ghi trong bảng.
  **Người còn sống** không bao giờ có khung tưởng niệm, nến, « In memoria », và không chuyển ảnh màu sang đen trắng.
- Giữ nguyên: cắt thẳng giữa cảnh, chớp trắng 2 khung giữa các chương, khoảng 1/3 ảnh đẩy vào nhẹ 3–5%, không lia, ảnh tĩnh không quá 7 s,
  chữ tiếng Ý chép y nguyên cột « Chữ trên màn hình », không đưa chữ tiếng Việt lên hình.
- Không có ảnh nào dùng quá 2 lần trong cả tập (lặp 1 lần là được). Không có 2 cảnh liền nhau dùng cùng ảnh.

## 4. Bước 1: gửi khung tĩnh và DỪNG chờ duyệt
Trước khi dựng hết, xuất khung tĩnh 1920×1080 của các cảnh **1, 2 (khung cuối), 19, 23, 44, 46**, và thêm 1 khung giữa cảnh của **85, 101, 118, 140**.
Đẩy lên nhánh `ban-nhap/vacanze-full`, thư mục `ban-nhap/vacanze-full/khung-duyet/`. Gửi link thư mục, rồi **dừng, chờ chủ kênh duyệt**. Chưa dựng cả video.

## 5. Bước 2: dựng cả video (sau khi chủ kênh duyệt khung)
1. `scripts/preflight.py`, `scripts/qa_check.py` 0 lỗi, `python -m pytest -q tests` qua (gồm test glyph ở mục 2.3).
2. Dựng bản cuối không số cảnh: 1920×1080, 30 fps, H.264, AAC, từ 0 tới hết voice.
3. Tự soát: xuất 1 khung giữa mỗi cảnh 1–189, ghép thành bảng xem nhanh (`bang-189-canh.jpg`). Kiểm tra theo mục 3,
   nhất là: mặt không bị cắt, không màn chữ trống ngoài dòng ĐỒ HOẠ, không chữ đè mặt, không ô vuông thay ký tự, không ảnh dùng quá 2 lần.
4. Giao trên nhánh `ban-nhap/vacanze-full`, thư mục `ban-nhap/vacanze-full/`: `bang-189-canh.jpg`, `report.md` (đã làm gì, ảnh nào không chắc, cảnh nào còn lỗi).
5. **File video vượt giới hạn 100 MB của GitHub**, nên giao theo thứ tự ưu tiên:
   - (a) Tạo GitHub Release `vacanze-full-v1` trên repo, đính kèm `vacanze-di-natale-full.mp4` (bản 1080p, giới hạn 2 GB một file).
     Link tải trực tiếp: `https://github.com/phamducnham3333-sketch/KENH-Y-Dopo-i-Titoli-di-Coda/releases/download/vacanze-full-v1/vacanze-di-natale-full.mp4`.
   - (b) Nếu không tạo được Release: cắt file thành các phần dưới 95 MB (`split -b 95m vacanze-di-natale-full.mp4 vacanze-di-natale-full.mp4.part-`),
     commit các phần vào `ban-nhap/vacanze-full/`, ghi trong `report.md` lệnh ghép lại cho Windows
     (`copy /b vacanze-di-natale-full.mp4.part-aa + vacanze-di-natale-full.mp4.part-ab + … vacanze-di-natale-full.mp4`) và macOS/Linux (`cat vacanze-di-natale-full.mp4.part-* > vacanze-di-natale-full.mp4`).
     Kèm thêm một bản xem nhanh 720p dưới 95 MB (`vacanze-di-natale-full-720p.mp4`) để xem ngay không cần ghép.
   Mở thử từng link, phải tải được.
6. Commit thay đổi engine/test riêng với commit giao video. Gửi lại: hash commit, link tải trực tiếp, link `bang-189-canh.jpg`. Dừng, chờ duyệt.
