# Il ciclone · Tập 5

| File | Cảnh | Thời lượng | Byte | Khung | Đỉnh âm |
|---|---|---:|---:|---:|---:|
| [A](il-ciclone-A.mp4) | 1–88 | 07:46,033 | 64 027 709 | 13 981 | −1,6 dB |
| [B](il-ciclone-B.mp4) | 89–184 | 07:44,100 | 58 857 109 | 13 923 | −2,0 dB |

H.264 yuv420p, 1920×1080, 30 fps, AAC 48 kHz. Giữ tốc độ và cao độ voice, 66 hiệu ứng nhẹ, không nhạc nền và không tiếng nguồn video.

- 41/41 kiểm thử đạt. Preflight 0 lỗi, 1 cảnh báo vì chủ kênh yêu cầu bỏ nhạc nền. Cả hai MP4 đều qua qa_check và giải mã toàn bộ với 0 lỗi.
- Tổng cộng 44 645 769 mẫu ở 48 kHz. Đối chiếu voice đầu, giữa, cuối mỗi phần và quanh ba điểm nối đều lệch 0 mẫu. Mốc vào hình sai lệch tối đa 0,0162 giây do làm tròn theo khung.
- Đã xem đầu, giữa, cuối 202 dòng và 123 khung cảnh 1. Kiểm riêng 10 chớp trắng, mỗi chớp 2 khung. Cảnh 40 giữ khung cuối 28 khung hình. Cảnh 55 đứng yên để giữ hình phủ kín dưới giới hạn phóng. 61 dòng có chuyển động đẩy nhẹ.
- Đã cập nhật vùng cắt trong CSV. [17 bảng ghép và 15 ảnh Full HD](khung-tu-video/) lấy từ MP4. Mốc dưới ô tính riêng từng phần theo bảng dựng.

### File A · Sửa vùng phóng

Chỉ mã hóa lại cảnh 46, 62 và 69. Đã so khớp toàn bộ gói âm thanh và các khung ngoài ba cảnh với bản trước. Ba kiểm thử so sánh vùng chữ đầu và cuối trước khi nén H.264. Ảnh cảnh 46 lấy từ MP4 mới tại khung [đầu](khung-tu-video/canh-46-dau.png), [giữa](khung-tu-video/canh-46-giua.png) và [cuối](khung-tu-video/canh-46-cuoi.png). Các bảng ghép cũ giữ nguyên.
