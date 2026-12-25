# Sửa bố cục toàn tập Vacanze di Natale: ảnh to, không viền

Tiếp từ bản hiện tại trên nhánh `ban-nhap/vacanze-full` (commit 2c91d80). Đọc các file trên nhánh `claude/project-thread-eby3rf`, thư mục `episodes/vacanze-di-natale/sua_bo_cuc/`:
- `bang_sua_189_canh.csv`: cách sửa từng cảnh (bố cục, file ảnh, độ phóng, chữ trên hình, ghi chú). Bảng này thắng mọi luật cũ.
- `mau_bo_cuc_moi.jpg`: mẫu đã được chủ kênh duyệt. Cột trái là bản cũ (sai), cột phải là bố cục mới (đúng).
- `mau_canh1_A.jpg`: mẫu mở đầu kiểu C của cảnh 1–2 (giữ nguyên, không áp bố cục mới).

## 1. Bỏ luật cũ
Bỏ hẳn (trừ cảnh 1 và 2): kiểu KHUNG, viền kem #FFF8E7, giới hạn 970 px hoặc 1700 px, luật "không phóng quá 2 lần". Không còn ảnh nhỏ nằm giữa nền mờ.

## 2. Bố cục mới, áp cho mọi cảnh có ảnh (cả cảnh trước đây để tràn)
- **PHỦ KÍN**: ảnh ngang phủ kín 1920×1080 và không viền. Chọn vùng cắt sao cho đủ mọi mặt, không cắt đỉnh đầu hay cằm.
- **CAO HẾT KHUNG**: ảnh dọc hoặc vuông cao đủ 1080 px, đặt lệch về một bên, không viền. Phía còn lại là chính ảnh đó làm mờ và tối. Chữ của cảnh đặt to ở phía trống (khoảng 64–80 px), không đè lên người, như mẫu hàng 2.
- **CHIA ĐÔI**: mỗi ảnh phủ kín một nửa 960×1080, mặt hai bên to gần bằng nhau, giữ vạch vàng ở giữa, như mẫu hàng 3 và 4.
- **TO HẾT CỠ ĐỦ MẶT** (cảnh 68, 85, 111, 138, 170): phóng ảnh to nhất có thể mà vẫn đủ mọi mặt. Phần còn trống lấp bằng nền mờ của chính ảnh, không viền.
- **THẺ** (thẻ vai và thẻ tưởng niệm): ảnh phủ kín nửa phải 960×1080, chữ giữ bên trái.
- **GIỮ, NGOẠI LỆ**: cảnh 1 và 2 (00:00–00:10.6) là mở đầu kiểu C đã chốt theo mẫu `mau_canh1_A.jpg`: lưới 6 ảnh riêng có viền, tên và vai dưới ảnh, rồi lật dần sang ảnh hôm nay. **Không** áp bố cục phủ kín, **không** bỏ viền ở hai cảnh này. Giữ nguyên như bản 2c91d80, bản này đã khớp mẫu. Các cảnh đồ hoạ cũng giữ như bản hiện tại.
- Ảnh cũ nhỏ cứ phóng to theo bảng, chấp nhận hơi mềm. Có thể làm nét nhẹ, nhưng **không dùng AI để vẽ thêm hay tái tạo mặt**.
- Không được cắt mặt người ở bất kỳ cảnh nào. Nhãn chữ và câu trích không được đè lên mặt: nếu dải chữ dưới đáy chạm mặt thì dời sang góc khác.
- Giữ nguyên nhịp đẩy nhẹ (push-in 3–5%) ở những cảnh đang có. Khi đẩy vẫn không được làm mất mặt.

## 3. Sửa riêng (chi tiết trong cột ghi chú của bảng)
- **Đổi ảnh**: cảnh 117 dùng 135.jpg, cảnh 166 dùng 156.jpg.
- **Chữ trên hình**: cảnh 7 chỉ ghi "1983". Bỏ chữ ở các cảnh 30, 98, 102, 144, 145, 159, 160, 181. Cảnh 113 ghi "ANNI '90" bên trái và "OGGI · 2026" bên phải. Cảnh 161 ghi "anni 2000". Mọi cảnh còn lại giữ nguyên chữ.
- **Cảnh 7**: vòng khoanh đặt tâm đúng giữa mặt Baroni và ôm trọn đầu.
- **Viền trắng trong ảnh gốc**: cắt bỏ ở cảnh 4 (mép trái), 48 (mép phải) và 65 (mép trên).
- **Cảnh 4**: ảnh cao hết khung đặt bên phải, câu hỏi chữ to bên trái, như mẫu hàng 2.
- **Cảnh 59 và 76**: câu trích không được đè cằm.
- **Khung cuối**: bỏ ô video và vòng ISCRIVITI giả.
  - Cảnh 188 (17:59.8–18:08.4): ảnh nhóm 4.jpg cao hết khung, đặt bên phải. Bên trái chỉ một dòng chữ to: "In che anno l'avete visto? E con chi?"
  - Cảnh 189 (18:08.4 đến hết): ảnh 53.jpg (Nicheli vai Zampetti) phủ kín khung, mặt lệch về 1/3 bên trái để chừa chỗ cho end screen của YouTube. Không chữ, không ô, không nút.
- Sau khi đổi ảnh, không được có hai cảnh liền nhau dùng cùng một ảnh, và không ảnh nào dùng quá 2 lần (lưới mở đầu tính riêng).

## 4. Giữ nguyên
Tiếng (voice gốc, tiếng trượt, tiếng đếm), mốc giờ từng cảnh, độ dài 18:18.5, chớp trắng chuyển chương, 1920×1080 30 fps, font và màu chữ. Không thêm nhạc.

## Bước 1: gửi khung tĩnh để duyệt, rồi DỪNG
- Bảng xem nhanh: mỗi cảnh có thay đổi một khung giữa cảnh, mỗi ô rộng ít nhất 640 px, ghi số cảnh và mốc giờ dưới ô. Chia thành nhiều file, mỗi file khoảng 12 ô.
- 10 khung 1920×1080 của các cảnh 4, 7, 12, 60, 81, 85, 113, 138, 188 và 189.
- Đẩy lên nhánh `ban-nhap/vacanze-full` vào thư mục `duyet-bo-cuc/`, gửi link raw GitHub. Không gửi đường dẫn trong máy.
- **Dừng, chờ chủ kênh duyệt.** Chưa xuất video.

## Bước 2 (chỉ làm khi đã duyệt): xuất video
- Xuất 2 file MP4 độc lập, mỗi file mở xem được ngay và dưới 95 MB:
  - A: `vacanze-di-natale-A.mp4`, từ 00:00 đến 09:15.8
  - B: `vacanze-di-natale-B.mp4`, từ 09:15.8 đến hết
- Điểm cắt 09:15.8 là chỗ chuyển chương, đúng ranh giới cảnh. Tiếng của A và B phải nối khớp, không hụt hay lặp mẫu nào.
- Không chia file .part.
- Đẩy lên `ban-nhap/vacanze-full` và gửi link raw GitHub của từng file.
- Kèm `bang-189-canh.jpg` mới và một báo cáo ngắn.
