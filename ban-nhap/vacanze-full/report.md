# Vacanze di Natale · Bản toàn tập

[Bảng xem nhanh 189 cảnh](bang-189-canh.jpg) · [Mười khung đã duyệt](khung-duyet/)

## Đối chiếu với bản 035846c

- [Cảnh 106](canh-106.jpg) giữ nguyên ảnh và watermark. Wikimedia Commons trả HTTP 403 nên chưa tải được ảnh tự do thay thế.
- [Cảnh 117](canh-117.jpg) giữ nguyên. [Cảnh 118](canh-118.jpg) dùng phần bên phải của ảnh 130, từ (504, 5) đến (883, 454), đặt trong khung viền trên nền mờ.
- Hai bản giữ nguyên 51.493 gói âm thanh và 32.811 gói hình ngoài thẻ Samantha. Thẻ chiếm 144 khung, từ 11:09.4 đến điểm chuyển cảnh 11:14.2, gồm khoảng nghỉ sau lời đọc.

## Tải và ghép video

GitHub từ chối nhận tệp đính kèm Release. Hai phần dưới đây giữ nguyên toàn bộ dữ liệu của MP4 Full HD. Mình đã tải lại và so sánh bản ghép với bản xuất, khớp từng byte.

- [Full HD phần aa, 90.000.000 byte](https://github.com/phamducnham3333-sketch/KENH-Y-Dopo-i-Titoli-di-Coda/raw/80bde5add3bb8f194871f1a45565ad463da94a32/ban-nhap/vacanze-full/vacanze-di-natale-full.mp4.part-aa)
- [Full HD phần ab, 73.795.588 byte](https://github.com/phamducnham3333-sketch/KENH-Y-Dopo-i-Titoli-di-Coda/raw/80bde5add3bb8f194871f1a45565ad463da94a32/ban-nhap/vacanze-full/vacanze-di-natale-full.mp4.part-ab)
- [Bản xem nhanh 720p, một file MP4](https://github.com/phamducnham3333-sketch/KENH-Y-Dopo-i-Titoli-di-Coda/raw/80bde5add3bb8f194871f1a45565ad463da94a32/ban-nhap/vacanze-full/vacanze-di-natale-full-720p.mp4)

Tải hai phần về cùng thư mục, giữ nguyên tên. Mở cửa sổ lệnh trong thư mục đó và chạy lệnh tương ứng. Mỗi phần riêng lẻ chưa phải là một video hoàn chỉnh.

**Windows, Command Prompt (cmd.exe)**

```bat
copy /b vacanze-di-natale-full.mp4.part-aa + vacanze-di-natale-full.mp4.part-ab vacanze-di-natale-full.mp4
```

**macOS hoặc Linux, Terminal**

```sh
cat vacanze-di-natale-full.mp4.part-aa vacanze-di-natale-full.mp4.part-ab > vacanze-di-natale-full.mp4
```


## Nội dung bản giao

- Dựng từ bảng v12, tiếp nối commit `000b5fd`. Giữ bố cục ảnh, dải chữ và nền mờ của bản nháp lần 2. Bản xuất không có số cảnh. Bảng xem nhanh ghi số và thời điểm bên dưới mỗi ảnh.
- Dùng giọng đọc gốc liên tục đến hết tệp, không cắt theo phụ đề. Chỉ thêm tiếng trượt và tiếng đếm. Chủ kênh thêm nhạc sau.
- Mở đầu dùng ảnh 83 của Brega và giữ nguyên hai ô Brega, Garrone qua nhịp lật. Thẻ 19 giữ phần tóc ở mép như đã duyệt. Cảnh 31 sử dụng ảnh màu từ 55.
- Cảnh 44 dùng phép chiếu lùi xa để thấy trọn nước Ý. Bergamo ở 45,70° Bắc, 9,67° Đông, tương ứng điểm (816, 345). Bán kính chấm vàng tăng từ 12 lên 24 px. Nhãn nằm bên phải chấm. Phép thử xác nhận Bergamo và Roma nằm trên đất liền, hai điểm kiểm tra ngoài khơi nằm trên biển.
- Cảnh 140 dùng phần ảnh từ (745, 76) đến (1237, 609). Chỉ giữ người đeo kính ở bên phải theo xác nhận của chủ kênh. Vùng cắt bỏ quảng cáo ở mép trên và giữ đầu, vai trên nền mờ.
- Cắt logo ở 101 và quảng cáo ở 41. Đã điều chỉnh vùng ảnh ở 24, 71, 107, 112 và 170 để giảm chữ và logo trên ảnh nguồn. Giữ nguyên bìa tiếng Ý ở 84 và bảng tên đường ở 95 vì đó là nội dung của ảnh.
- Tưởng niệm một lần cho mỗi người ở 54 (Guido Nicheli), 94 (Mario Brega), 132 (Karina Huff) và 164 (Riccardo Garrone). Những ảnh tư liệu vốn đơn sắc được giữ nguyên, không chuyển ảnh màu của người còn sống sang đen trắng.
- Các cảnh 110, 151, 177, 188 và 189 lần lượt có dòng thời gian ba mốc, nút đăng ký, số đếm tới 150, câu hỏi và phần giới thiệu tập kế tiếp. Vùng video và đăng ký là hình minh họa để chủ kênh gắn phần tử tương tác trong YouTube Studio.

## Cách xử lý các điểm mâu thuẫn

- Cảnh 189 bắt đầu ở 18:08.4, chỉ còn khoảng 10,1 giây giọng đọc. Để giữ mốc lời và đủ 20 giây màn kết, hai vị trí video và đăng ký xuất hiện từ 17:58.5, dưới câu cuối của 187 và câu hỏi 188. Tiêu đề “I ragazzi della 3ª C” xuất hiện đúng mốc 189. Không kéo dài sau voice.
- Hai file 161 và 162 trùng từng byte. Cảnh 162 giữ file do bảng chỉ định. Cảnh 161 dùng lại chân dung Garrone từ 152, nguồn ghi thập niên 2000, không xác nhận năm 1990. Cảnh 89 và 94 cùng hình ở hai kích thước, trình bày lần lượt theo kiểu ảnh minh họa và tưởng niệm.
- Các cảnh 56, 71, 102, 127, 128 và 168 dùng khung mờ để tránh cắt mất mặt, bỏ chữ hoặc giữ trần phóng khi đẩy nhẹ. Các thẻ có ảnh nhỏ giữ tỷ lệ gốc. Các mốc chuyển 4→5 và 22→23 ở 21,0 s và 121,6 s kế thừa phần 1 đã duyệt. Cảnh 55 nối sang 56 ở 05:09.4.
- Dùng 69 cảnh đẩy nhẹ, không lia. Chỉ 19 cảnh đồ họa không dùng ảnh. Đối chiếu nội dung tệp ảnh cho thấy không tệp nào được gán quá hai lần hoặc cho hai cảnh liền nhau. Các ô cố định trong lưới 1–2 được tính là một lần hiện liên tục. Các lần dùng lại ghi ở design.json.

## Những điểm cần chủ kênh lưu ý

- Xác định nhân vật theo bảng, tên file, chú thích và mô tả trang phục, không dùng nhận dạng khuôn mặt. Ảnh nhóm 85 giữ cả nhóm vì tay che mặt, vị trí Brega dựa trên chú thích. Ở 138 và 141 không xác định riêng từng người nên giữ bố cục nhóm.
- Ảnh 12b, 60, 81 và bìa 84 có ít điểm ảnh gốc. Ảnh 19 có tóc người bên cạnh. Ảnh 23, 29, 59, 99, 112, 126 và 170 vốn cận sát đỉnh đầu hoặc trán, không tái tạo phần bị thiếu. Cảnh 25 dùng cả ảnh theo duyệt.
- Năm chụp 2e và 55 chưa chắc chắn. Cảnh 30 là khung phim, không phải ảnh tại liên hoan Berlin. Ảnh 33 có ngày bài báo, chưa xác minh ngày chụp. Ảnh 29 và 53 có nhãn poster nhưng trông giống khung phim. Các cảnh thay poster theo v12 dùng ảnh diễn viên gần thời kỳ kể chuyện. Tựa và năm phim vẫn theo bảng.
- Danh sách nguồn ở images/sources.csv và credits.json. Một số ảnh chỉ ghi chủ kênh cung cấp hoặc Wikimedia Commons. Cần đối chiếu tác giả và giấy phép trước khi xuất bản công khai trên kênh.

## Kiểm tra

- Preflight 0 lỗi, 26 cảnh báo. Một cảnh báo về việc không có nhạc, 24 cảnh báo số hoặc năm trên hình không thấy trong đoạn lời gần đó, một cảnh báo về thời lượng 10,9 giây của cảnh 148. Giữ nguyên chữ v12, cảnh 148 có đẩy nhẹ.
- 38 bài kiểm thử qua, gồm kiểm tra đủ glyph cho cột chữ, thời gian khung, số lần dùng ảnh, bốn thẻ tưởng niệm, bản đồ và vùng cắt cảnh 140.
- QA video 0 lỗi. H.264 1920 × 1080, 30 fps, 32.955 khung. Hình dài 18:18.500, một luồng AAC dài 18:18.475. Chênh 25 ms do làm tròn lên khung hình đầy đủ. Đỉnh âm −1,7 dBFS. Không phát hiện đoạn đen quá 0,5 giây hay hiệu ứng chồng nhau.
- Đọc lại các khung trước và sau 12 lần chuyển chương trong MP4. Mỗi lần có đúng hai khung trắng. Màn kết nằm trên 600 khung cuối.
- Dung lượng 163.795.588 byte. SHA-256 của video đầy đủ là `5acceaaa51bb7d6cda2e78714a00f04f5dc65e5f5e83042ff74922083b26e72c`.
