# Lệnh cho Codex: SỬA bản nháp PHẦN 1 « Vacanze di Natale » (cảnh 1–55, 00:00 → 05:08.6)

Repo: `phamducnham3333-sketch/KENH-Y-Dopo-i-Titoli-di-Coda`.
- Đầu vào mới (ảnh thay, bảng v11, ảnh mẫu): nhánh `claude/project-thread-eby3rf`, thư mục `episodes/vacanze-di-natale/`.
- Bản nháp trước của bạn: nhánh `ban-nhap/vacanze-phan1` (commit `b7d2bd3`). Sửa tiếp trên chính engine, storyboard và font bạn đã dùng cho bản đó.

Mọi tọa độ và cỡ chữ trong lệnh này tính trên khung 1920×1080. Nếu bản nháp xuất 1280×720 thì co tất cả theo cùng tỉ lệ (×2/3).

Chỉ sửa và dựng lại PHẦN 1 (cảnh 1–55). **Không làm phần 2.** Giữ nguyên những gì đã đúng: mốc thời gian từng cảnh (đã khớp voice), voice, chữ tiếng Ý, không nhạc nền.

## 1. Đầu vào đã đổi
- Bảng phân cảnh: dùng `episodes/vacanze-di-natale/phan_canh_v11.xlsx` thay cho v10. Cùng cột như v10. Khác v10 ở:
  cảnh 4, 30, 33, 43, 55 (ảnh mới), và mốc thời gian cảnh 55 sửa thành `05:00.0 – 05:07.9` (v10 ghi nhầm `04:60.0`).
- Ảnh trong `episodes/vacanze-di-natale/images/`:
  - `4.jpg` (thay `4.avif`, đã xoá): ảnh nhóm diễn viên phim 1983. Trước đây cảnh 4 và cảnh 12 trùng ảnh.
  - `30.jpg`: ảnh phim « Diario di un vizio » (1993). Ảnh cũ không phải năm 1993.
  - `33.jpg` (thay `33.png`, đã xoá): Jerry Calà trước đám đông khán giả. Ảnh cũ là poster ghi tháng 7, mâu thuẫn chữ « marzo 2023 ».
  - `43.jpg`: Guido Nicheli thập niên 80 (trước đây trùng hệt `45.jpg`).
  - `55.jpg`: Jerry Calà vẫy tay, đủ mặt (ảnh cũ bị mất trán, mắt).
- Bảng cỡ ảnh: `episodes/vacanze-di-natale/co_anh_phan1.csv` (kích thước gốc, kiểu TRÀN/KHUNG, cỡ hiển thị tối đa của từng ảnh phần 1).
- Ảnh mẫu cảnh 1 đã được chủ kênh duyệt: `episodes/vacanze-di-natale/mau/canh1_mau_A.jpg`.

## 2. Lỗi chủ kênh đã duyệt sửa (bắt buộc)

### 2.1 Cảnh 1: dựng đúng như `mau/canh1_mau_A.jpg`
Khung 1920×1080:
- Nền: `docs/quy-chuan-v3/nen_be_tong.jpg` phủ kín, độ sáng 55%.
- Tiêu đề « 43 ANNI DOPO »: Merriweather Black 64 px, #F5B82E, căn giữa, mép trên ở y = 40.
- Lưới 3 cột × 2 hàng. Mỗi ô ảnh 480×330, viền #FFF8E7 dày 4 px. Mép trái các cột x = 120, 720, 1320. Mép trên các hàng y = 140 và 605.
- Dưới mỗi ảnh, căn giữa theo ảnh: tên thật Merriweather Regular 44 px #FFF8E7, mép trên ở y_ảnh + 344.
  Tên vai Merriweather Bold 48 px #F5B82E, mép trên ở y_ảnh + 392.
- Vùng cắt (tọa độ px trên ảnh gốc, rồi co về 480×330):

| Ô | Ảnh | Vùng cắt (x1, y1, x2, y2) | Tên thật | Tên vai |
|---|---|---|---|---|
| 1 | 1a.jpg | 360, 103, 1560, 928 | Jerry Calà | Billo |
| 2 | 1b.png | 372, 54, 663, 254 (chỉ cô gái) | Stefania Sandrelli | Ivana |
| 3 | **2c.jpg** (thay 1c: ảnh 1c bị tay che mặt) | 11, 100, 661, 547 | Mario Brega | Arturo Marchetti |
| 4 | 1d.jpg | 33, 0, 408, 257 | Claudio Amendola | Mario Marchetti |
| 5 | 1e.png | 95, 47, 432, 279 | Riccardo Garrone | Giovanni Covelli |
| 6 | 1f.jpg | 0, 18, 417, 305 | Christian De Sica | Roberto Covelli |

- Cảnh 2 dùng đúng lưới, cỡ chữ và vị trí này, chỉ đổi tiêu đề sang chữ của cảnh 2 và lật từng ô sang ảnh hôm nay (2a, 2b, 2d, 2e).
  Brega (mất 1994) và Garrone (mất 2016) giữ ảnh cũ, giống cảnh 1. Vùng cắt ảnh hôm nay: lấy đầu và vai, đủ trán, đủ cằm.

### 2.2 Ảnh phải to, không để ảnh nhỏ giữa nền trống
Áp dụng cho mọi cảnh có ảnh (trừ cảnh 1, 2 và thẻ diễn viên 19, 39), theo `co_anh_phan1.csv`:
- **TRÀN**: ảnh phủ kín 1920×1080 khi phóng không quá 1,5 lần. Vùng cắt giữ đủ đầu và mặt người chính.
- **KHUNG**: ảnh nhỏ hơn thì đặt giữa khung, viền #FFF8E7 4 px. Cao tối đa 970 px, rộng tối đa 1700 px,
  **không phóng quá 2 lần kích thước gốc** để không vỡ hình (cỡ tối đa từng ảnh có trong CSV, ví dụ 43.jpg 447×447 → tối đa 894×894,
  30.jpg → 1455×970, 4.jpg → 883×970). Không được để thấy nền bê tông trống quanh ảnh:
  phần khung trống lấp bằng chính ảnh đó phóng phủ kín 1920×1080, làm mờ mạnh (Gaussian khoảng 40 px), độ sáng 45%.
- Nếu ảnh gốc đã bị cắt mất trán, mắt hoặc cằm của người chính thì không dùng: ghi vào báo cáo. Không tự cắt thêm vào đầu hay mặt.
- Cảnh 25: dùng cả ảnh theo kiểu KHUNG, không cắt thành dải dọc hẹp.

### 2.3 Không cắt sang màn chữ trên nền trống
Ở bản trước, cảnh 8, 14, 26, 31, 52 và 55 chỉ hiện ảnh nửa đầu rồi cắt sang màn chữ trên nền bê tông. Sửa lại: **ảnh hiện suốt cả cảnh**,
chữ nằm trên ảnh theo kiểu ở mục 2.4. Chỉ 6 dòng ĐỒ HOẠ (18, 44, 46, 47, 49, 50) mới được là màn không có ảnh.
Cảnh 47: hiện cả câu cùng lúc (mờ dần vào), không hiện từng nửa câu.

### 2.4 Một kiểu chữ chung, cỡ vừa
Chủ kênh chê chữ quá to. Cỡ chữ mới (thay các cỡ ghi trong quy chuẩn v3):
- **Nhãn** (địa danh, năm, tên người, dòng chữ thường): Atkinson Hyperlegible Bold 44 px, #FFF8E7, trên dải nền đặc #161513 độ đục 88%,
  đệm 16 px trên dưới, 28 px hai bên, góc dưới trái, cách mép trái 96 px, cách mép dưới 96 px. Muốn nhấn thì dùng một gạch đứng #F5B82E rộng 6 px ở trái dải.
- **Câu nói** (« … » — tên): Merriweather Italic 48 px #FFF8E7, tên người nói Atkinson Hyperlegible Bold 36 px #E8DEC8 xuống dòng,
  cùng kiểu dải nền đặc, căn giữa, mép dưới dải cách mép dưới khung 96 px. Tối đa 2 dòng, mỗi dòng tối đa 1400 px.
- **Thẻ diễn viên** (19, 39): giữ bố cục cũ (ảnh 52% bên phải), nhưng « NEL RUOLO DI » 44 px, tên vai 88 px, tên thật 56 px.
- **Màn đồ hoạ** (18, 47): Merriweather Italic 56 px, căn giữa.
- Mọi chữ không được đè lên mặt người. Nếu dải chữ góc dưới trái che mặt thì chuyển sang góc dưới phải.
- Bỏ mọi kiểu chữ khác đang dùng ở bản trước (chữ trắng không nền, chữ Merriweather nổi giữa nền...).

### 2.5 Trùng ảnh
- Cảnh 4 giờ dùng `4.jpg` mới. Cảnh 12 giữ 12a + 12b như bảng.
- Cảnh 43 dùng `43.jpg` mới, cảnh 45 giữ `45.jpg`.

### 2.6 Số cảnh ở góc
Bản nháp vẫn để số cảnh, nhưng chuyển lên góc **trên** phải, 28 px, độ đục 60%, không đè lên chữ hay ảnh trong lưới.
Bản xuất cuối không có số này.

## 3. Nên sửa (chủ kênh đã đồng ý)
- **Bản đồ cảnh 44, 49, 50** đang thô. Dựng lại gọn hơn: chỉ một màu đất #E8DEC8 độ đục 85%, không vẽ biên giới các nước,
  bản đồ chiếm khoảng 80% khung. Chấm vàng #F5B82E có vòng sóng lan ra. Nhãn theo kiểu ở mục 2.4, đặt sát chấm nhưng không đè lên đường bờ biển.
  Cảnh 44 phóng gần vào nước Ý. Cảnh 49 → 50: cùng một bản đồ, đường cong vàng vẽ dần từ Rio de Janeiro sang Porto Ercole (không phải đường thẳng).
- **Cảnh 46**: chuông cửa giống thật hơn (biển tên bằng đồng, chữ khắc). Chữ « DOGUI » đảo dần các chữ cái thành « GUIDO » trong khoảng 1,5 s.
- **Cảnh 41 và 42** là cùng một cảnh phim: cảnh 41 cắt chặt vào Guido Nicheli (người đeo kính râm) và bỏ hẳn dòng chữ quảng cáo ở mép trên ảnh gốc.
  Cảnh 42 để cả ảnh theo kiểu KHUNG.
- **Cảnh 19 và 35** dùng lại ảnh mở đầu (19 = 1a, 35 = 2a). Đổi khung cắt cho khác: cảnh 19 cắt riêng Jerry Calà, cảnh 35 đẩy vào nhẹ 4%.

## 4. Luật giữ nguyên
- Không đổi mốc thời gian. Cắt thẳng giữa cảnh. Giữa chương chớp trắng 2 khung.
- Khoảng 1/3 ảnh đẩy vào nhẹ 3–5%, không lia. Ảnh tĩnh không quá 7 s.
- Người còn sống không bao giờ đen trắng hay khung tưởng niệm. Cảnh 54 tưởng niệm Guido Nicheli giữ như cũ.
- Không nhận dạng khuôn mặt. Ảnh nào không chắc là ai thì ghi vào báo cáo.
- Chữ trên hình chép y nguyên cột « Chữ trên màn hình » (tiếng Ý).

## 5. Kiểm tra và giao
1. `scripts/preflight.py` và `scripts/qa_check.py` 0 lỗi, `python -m pytest -q tests` qua.
2. Dựng bản nháp phần 1: `--draft --end 308.6`. Không dựng phần sau.
3. Tự soát trước khi giao: xuất 1 khung giữa mỗi cảnh 1–55, ghép thành bảng xem nhanh. Kiểm tra: không ảnh nào nhỏ giữa nền trống,
   không có màn chữ trên nền trống ngoài 6 cảnh đồ hoạ, không chữ đè mặt, không ảnh nào phóng quá 2 lần, không 2 cảnh liền nhau trùng ảnh.
4. Đẩy lên GitHub, nhánh `ban-nhap/vacanze-phan1` (ghi đè thư mục `ban-nhap/vacanze-phan1/`):
   - `vacanze-di-natale-phan1-nhap-v2.mp4`
   - các ảnh khung: cảnh 1, 2, 4, 19, 25, 30, 33, 43, 44, 47, 52, 55, và bảng xem nhanh cảnh 1–55
   - `report.md`: đã sửa gì theo từng mục 2.1–3, còn gì chưa làm được, ảnh nào không chắc.
   Commit thay đổi engine/test riêng với commit bản nháp. Nếu mp4 lớn hơn 100 MB thì nén lại (H.264, CRF 23, 1080p) cho vừa.
5. Gửi lại: hash commit và **link tải trực tiếp** dạng
   `https://github.com/phamducnham3333-sketch/KENH-Y-Dopo-i-Titoli-di-Coda/raw/ban-nhap/vacanze-phan1/ban-nhap/vacanze-phan1/vacanze-di-natale-phan1-nhap-v2.mp4`
   (mở thử link, phải tải được). Dừng, chờ duyệt. Không làm phần 2.
