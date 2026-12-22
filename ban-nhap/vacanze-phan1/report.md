# Báo cáo tập vacanze-di-natale

- Thời lượng: 308.6 s (5:08.6), 55 cảnh, 59 lượt ảnh, 59 tên file khác nhau
- Bố cục: shots 38, note 4, poster 3, map 3, name_card 2, ensemble 1, flip 1, split 1, bell 1, memoriam 1
- Cảnh có chữ: 48/55 (87%)
- Cảnh dài nhất: dòng 55 (8.6 s, shots)
- Ảnh trùng dữ liệu ở các cặp 1a và 19, 2a và 35, 43 và 45. Xem design.json.

## Preflight: 0 lỗi, 5 cảnh báo

- storyboard không khai báo nhạc nền
- cảnh 10 (dòng 10, shots): số «1983» trên màn hình không thấy trong lời đọc dòng 8–12 (lời đọc có thể viết bằng chữ: kiểm tra tay)
- cảnh 24 (dòng 24, shots): số «70» trên màn hình không thấy trong lời đọc dòng 22–26 (lời đọc có thể viết bằng chữ: kiểm tra tay)
- cảnh 34 (dòng 34, shots): số «40» trên màn hình không thấy trong lời đọc dòng 32–36 (lời đọc có thể viết bằng chữ: kiểm tra tay)
- cảnh 54 (dòng 54, memoriam): số «1934» trên màn hình không thấy trong lời đọc dòng 52–56 (lời đọc có thể viết bằng chữ: kiểm tra tay)

## QA video `vacanze-di-natale-phan1-nhap.mp4`: 0 lỗi


Đã kiểm tra 9.258 khung ở 30 fps, 1280 × 720, một luồng AAC, đỉnh âm −1,1 dBFS. Chớp trắng đúng 2 khung tại 41,5 s, 100 s và 192,3 s.

## Những ảnh cần chủ kênh soát

Mình dùng tên file, vị trí, trang phục, bảng v10 và chú thích nguồn. Danh tính và năm chụp chưa được xác minh độc lập.

- **1b, 1c, 1e**. Giữ màu gốc, kể cả ảnh 1b vốn đơn sắc. Cắt theo cô gái duy nhất, người đội mũ giữa ảnh và người áo trắng. Bảng suy tên Mario Brega ở 1c từ thứ tự tên file. 1f dùng bản cắt sẵn 480 × 360.
- **2c và 2e**. 2c là tư liệu phim năm 1973 theo CSV. Không gắn nhãn hôm nay. 2e ứng với Christian De Sica ở ô thứ sáu. Đường dẫn bài nguồn của 2e mang năm 2020, chưa xác minh được khoảng 2024–2026 trong bảng. Ô Riccardo Garrone giữ nguyên vì không có ảnh thứ hai.
- **7**. Ảnh và khoanh vùng theo bảng. Sheet nhân vật chưa xác minh vai của Paolo Baroni trong phim này.
- **19**. Ảnh gốc có hai người sát nhau nên phần cắt riêng Jerry Calà khá mềm. Ảnh 25 cũng cắt riêng người nam theo chú thích.
- **24, 29, 53**. 24 là bìa tạp chí tháng 4/1980 theo CSV, đã cắt bỏ tên tạp chí. 29 và 53 có nhãn POSTER nhưng file trông giống khung phim. Dùng đúng file, đặt giữa khung.
- **30 và 55**. Hai ảnh có cùng bố cục và trang phục nhưng bảng ghi hai thời điểm khác nhau. Không có chứng cứ độc lập cho mốc Berlin 1993. Ảnh 55 bị cắt trán ngay trong nguồn. Câu tiễn biệt chuyển sang nền bê tông khi giọng đọc tới lời trích.
- **33**. File là áp phích sự kiện ghi 11 luglio 2023, khác với chữ “marzo 2023” trong bảng. Cần kiểm tra trước khi xuất bản.
- **43 và 45**. Hai file trùng nội dung, dùng hai khung cắt. Các trường hợp dùng lại ghi trong design.json.
- CSV còn một số nguồn chỉ ghi Wikimedia Commons hoặc chủ kênh cung cấp. Cần đối chiếu giấy phép và tác giả trước khi xuất bản.

## Mốc dựng

- Voice gốc dài 1.098,475 giây. scripts/cut_points.py cho thấy khoảng lặng 307,80–309,60 giây. Phần 1 lấy liên tục từ 0 đến 308,60 giây. Không cắt tiếng theo SRT.
- Hàng 55 ghi 04:60.0, tương đương 05:00.0. Chuyển hình 4→5 ở 21,0 giây và 22→23 ở 121,6 giây để ảnh tĩnh không quá 7 giây. Cảnh 12 thêm vế phải theo lời kể ở 59,5 giây.
- 55 chuỗi chữ khớp cột Chữ trên màn hình, kể cả ô trống. Tên và vai mở đầu lấy từ sheet Nhân vật. Dấu phân cách ở thẻ và khung chia đôi được thể hiện bằng bố cục.
- Ảnh 8 và 31 dẫn vào ghi chú. Các cảnh 18, 44, 46, 47, 49, 50 là đồ họa không dùng ảnh. Dữ liệu bản đồ Natural Earth thuộc phạm vi công cộng.
- Bốn cảnh báo số ở 10, 24, 34 và 54 giữ nguyên theo bảng v10. Nháp không có nhạc nền theo yêu cầu. Chỉ dùng hiệu ứng trượt ở hai thẻ vai.
