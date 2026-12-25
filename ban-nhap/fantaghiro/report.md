# Fantaghirò · Bản duyệt video

163 cảnh, 185 dòng, 63 dòng có chữ. H.264 yuv420p 1920×1080, 30 fps. AAC stereo 48 kHz, không nhạc nền.

| Phần | Thời lượng | Số khung | Byte | Đỉnh âm |
|---|---:|---:|---:|---:|
| A | 08:11,300 | 14.739 | 63.195.418 | −2,3 dBFS |
| B | 07:18,233 | 13.147 | 60.062.617 | −2,2 dBFS |

- 38 kiểm thử đạt, 0 lỗi, 0 bỏ qua. Preflight 0 lỗi, chỉ cảnh báo không có nhạc. Quy tắc tên file của qa_check nhận thêm hậu tố -A và -B. Cả hai MP4 đạt 0 lỗi và giải mã trọn vẹn.
- Soát khung đầu, giữa, cuối của 185 dòng từ MP4. Kiểm riêng 9 lần chớp trắng hai khung, lấy khung nội dung ngay sau chớp. 59 dòng phóng nhẹ. Cảnh 139 hiện chữ lúc 13:03,6, cảnh 154 hiện đáp án lúc 14:37,5. Bảng dùng ảnh 154 lúc 14:38,2.
- Độ lệch so với voice gốc bằng 0 mẫu ở đầu, giữa và cuối từng phần. Chỗ nối 08:11,300 có 96.000 mẫu trong hai giây đối chiếu. Hình cuối giữ thêm 18 ms để tròn khung sau khi voice hết.
- 4a lấy mẫu 149 khung thành 147 để chuyển đúng 00:20,9. 14b đứng yên, neo trên và thu nhẹ chiều dọc khoảng 4% để đủ cằm và kín hai bên. 134 dùng màu nền cục bộ ở các góc. Đã căn đường chân chữ của các cặp tên, thẻ vai và câu nói.
