# Dopo i Titoli di Coda – Quy chuẩn dựng video (bản v3, chủ kênh duyệt 19/12/2026)

Kênh tiếng Ý kể chuyện diễn viên Ý: họ là ai trong phim, và đời họ ra sao **sau khi phim hết**.
Khán giả lớn tuổi, xem trên TV. Quy chuẩn này **cố ý khác hẳn** kênh Pháp Visages d'Antan, để hai kênh không
cùng một khuôn (rủi ro « inauthentic / mass-produced content » của YouTube).

Mẫu tham khảo: `dopo-titoli/phong-cach-moi-v3/` (khung tĩnh + clip demo), `dopo-titoli/mo-dau-hook/` (3 kiểu mở đầu).

## 1. Nhận diện

| Thành phần | Kênh Ý (dùng) | Kênh Pháp (KHÔNG dùng ở kênh Ý) |
|---|---|---|
| Nền | ảnh bê tông xám chủ kênh gửi (`phong-cach-moi-v2/nen_be_tong.jpg`), tối 38–50% | bordeaux, vân giấy |
| Chữ chính | trắng ấm `#FFF8E7` | kem `#F3ECE1` |
| Chữ phụ | kem `#E8DEC8` | — |
| Màu nhấn (duy nhất) | vàng hổ phách `#F5B82E` | vàng đồng `#D9B36C`, đỏ rượu vang |
| Ô nền sau chữ | đặc `#161513` | vùng tối mờ tan |
| Font tên / tên vai / năm | **Merriweather** 700–900, nghiêng 400 cho ghi chú | Playfair Display |
| Font nhãn / dòng phụ | **Atkinson Hyperlegible** Bold | Montserrat giãn chữ rộng |
| Ảnh cũ | đen trắng tương phản cao + hạt phim nhẹ | sepia |

**Dễ đọc cho người lớn tuổi (luật cứng):**
- Không dòng chữ nào dưới **44 px** (khung 1920×1080). Tên vai ≥ 104 px, tên người ≥ 72 px.
- Tương phản chữ/nền ≥ 7:1 (mục tiêu 10:1). Không chữ xanh dương, không chữ xám trên nền xám.
- Chữ trên ảnh luôn nằm trên ô nền đặc. Giãn chữ tối đa 3 px. Không quá 2 dòng chữ cùng lúc ngoài thẻ diễn viên.
- Atkinson Hyperlegible không có dấu tiếng Việt: chỉ dùng cho chữ tiếng Ý trên hình.

## 2. Mở đầu (5 giây đầu) – đổi theo từng tập (chủ kênh chọn 19/12/2026)

Ba kiểu, mỗi kiểu 3 nhịp, chữ hook phải khớp câu đầu của lời đọc:
- **A · Xưa → nay:** ảnh cũ đen trắng 1,5 s → cắt thẳng sang ảnh hôm nay → câu hỏi lớn (« Che fine ha fatto … ? »). Hợp tập về một người.
  Khung câu hỏi có 3 bố cục (chủ kênh duyệt 19/12/2026, mẫu ở `mo-dau-hook/v2/`):
  - **A1:** câu hỏi ở cột trái trên nền bê tông, ảnh hôm nay 58% bên phải, thấy trọn mặt.
  - **A2:** hai ảnh RIÊNG 2003 | hôm nay có viền và khoảng cách, câu hỏi phía trên, năm dưới mỗi ảnh.
  - **A3:** ảnh cũ như ảnh in đặt nghiêng góc trái, câu hỏi dưới nó, ảnh hôm nay bên phải.
  CẤM dải chữ ngang đè lên mặt người (bản v1 bị chê).
- **B · La riconosci?:** cận gương mặt chưa nói tên → câu hỏi cho người xem → lộ cả ảnh + thẻ tên vai. Cần ảnh gốc độ phân giải cao.
- **C · N anni dopo:** mỗi diễn viên MỘT ẢNH RIÊNG (có viền, cách nhau rõ, tên + tên vai dưới ảnh, không ghép chung một khung) → từng ảnh lật từ năm cũ sang hôm nay → « N anni dopo ». Hợp tập về cả dàn diễn viên.

Luật xoay vòng (chủ kênh chốt 19/12/2026, « kết hợp qua từng tập để không rập khuôn »):
- Xoay vòng qua 5 biến thể **A1, A2, A3, B, C**. Không dùng cùng biến thể ở 2 tập liền nhau; cùng kiểu chữ cái (A/B/C) không quá 2 tập liền nhau.
- Ghi biến thể đã dùng vào `design.json` → `"hook": "A2"`; trước khi dựng tập mới, đọc `hook` của 2 tập gần nhất để chọn.
Credits chạy chữ (« titoli di coda ») không còn là đoạn mở đầu: chỉ là một nhịp ngắn ≤ 3 s sau hook, có thể bỏ.

## 3. Các kiểu cảnh

1. **Thẻ diễn viên:** ảnh 52% bên phải; bên trái « NEL RUOLO DI » → **tên vai** (vàng, to nhất) → gạch vàng → tên diễn viên → « Kênh · năm ». Không đánh số 01/02.
2. **Allora / Oggi:** chia đôi cứng, vạch vàng 10 px, nhãn « ALLORA · năm » / « OGGI · năm » trên ô đặc, tên người ở dải dưới.
3. **Dải thời gian:** 3–5 mốc, mốc đang nói màu vàng, ảnh đúng mốc đó phía trên (không có ảnh đúng thời điểm thì để trống, không lấy ảnh sai năm).
4. **Nơi quay / địa danh:** ảnh màu, đẩy rất nhẹ, ô đặc góc dưới trái có viền vàng bên trái.
5. **Ghi chú của người kể:** 1–2 câu nhận xét RIÊNG của kênh, chữ nghiêng Merriweather trên nền bê tông, hiện từng câu (không gõ máy, không tiếng gõ).
6. **Ảnh tràn khung:** phần lớn đứng yên; chỉ khoảng 1/3 số cảnh đẩy vào nhẹ 3–5%. Không lia trái/phải/lên/xuống theo vòng như kênh Pháp.

### 3.1 Bộ 16 kiểu bố cục (chủ kênh duyệt 22/12/2026)

Mẫu: `dopo-titoli/vacanze-di-natale/bo-cuc-mau/` (ảnh tổng hợp có số, từng khung lớn, `bo_cuc_mau.md`: dùng khi nào, khác kênh Pháp ở đâu).
Code: `engine/bocuc.py` (nhánh dựng Vacanze), mẫu tĩnh `sua_bo_cuc/code/mau_bo_cuc.py`.

1 Mở đầu C · 2 Thẻ vai · 3 Ảnh ngang phủ kín + nhãn nhỏ · 4 Ảnh dọc + chữ to (A1) · 5 Hai ảnh đóng khung cân đối ·
6 Xưa/nay đóng khung · 7 Câu nói chữ dưới cằm · 8–9 Câu nói chia hai bên (đổi bên được) · 10 Số liệu · 11 Dải mốc năm ·
12 Ghi chú người kể · 13 Tưởng niệm · 14 Ảnh nhóm · 15 Bản đồ nơi sinh · 16 Khung cuối hỏi người xem.

Luật cứng:
- Ảnh không thu nhỏ giữa nền mờ, không viền vàng, không mép trắng, không dải thừa ở mép. Ảnh dọc có chữ: cao hết khung, sát một mép, chữ to trên nền bê tông tối.
- **Cấm đặt chữ ở vùng đầu** (chủ kênh chốt 22/12/2026), áp cho MỌI loại chữ: nhãn, lời người kể, câu nói nhân vật, số liệu. Vùng đầu tính từ đỉnh tóc đến cằm, kiểm ở khung đầu, giữa và cuối cảnh (vì ảnh chuyển động). Ưu tiên chữ ở dưới cằm; không đủ chỗ thì chia hai bên (ảnh một bên, chữ một bên).
- Câu nói hiện cả câu một lần, không gõ từng chữ, không tiếng gõ. Tên người nói màu vàng, không dưới 44 px.
- Hai ảnh: hai khung riêng viền kem, cách xa, chữ dưới mỗi khung (không ghép chia đôi sát nhau).
- Các kiểu nửa chữ nửa ảnh đổi bên trái/phải xen kẽ.
- **Tưởng niệm: ảnh người đã mất đen trắng ngay từ đầu cảnh** (chủ kênh chốt 22/12/2026). Chỉ ở cảnh tưởng niệm; người còn sống không bao giờ đen trắng.
- Khung cuối: câu hỏi cho phần bình luận + ảnh cả đoàn; không vẽ ô video hay nút giả.

## 4. Nhịp dựng
- Cắt thẳng giữa các cảnh. Giữa các chương: chớp trắng 2 khung.
- Chuyển động phải mượt: vùng cắt tính bằng số thực (affine, bicubic) từ ảnh nguồn phóng sẵn 2×, không cắt theo số nguyên điểm ảnh (lỗi giật ở bản v1).
- Một cảnh ảnh tĩnh ≤ 7 s; dài hơn thì tách hoặc xen đồ hoạ.

## 5. Chống tắt kiếm tiền (bám chính sách YPP hiện hành)
- Mỗi tập phải có góc nhìn riêng trong lời kể (ghi chú người kể, so sánh, nhận xét), không chỉ liệt kê dữ kiện.
- ≥ 10% cảnh là đồ hoạ tự dựng cho tập đó (thẻ diễn viên, allora/oggi, dải thời gian, địa danh…).
- Mỗi ảnh dùng cho đúng 1 cảnh (tập 3 cũ: một ảnh lặp tới 5 lần – không được lặp lại). Dùng lại phải ghi lý do trong `design.json` → `reuse_ok`.
- Không ảnh chụp màn hình trang báo, không ảnh còn watermark, không ảnh AI hay ảnh « phục hồi » bằng AI. Ghi nguồn từng ảnh vào `images/sources.csv`.
- Giọng đọc khác giọng kênh Pháp. Không tạo giọng giả người thật.
- Nhạc nền phải có giấy phép, đổi bài giữa các tập; không dùng một bài cho mọi tập.

## 6. Chữ trên thumbnail (chủ kênh chốt bộ A, 22/12/2026)

Mọi tập chỉ dùng 2 font này trên thumbnail. Font trong video (mục 1) không đổi.

| Thành phần | Font | Màu |
|---|---|---|
| Chữ chính, to nhất, 1–2 dòng | **Anton** | kem `#FFF8E7` |
| Tên phim (có thể bỏ nếu chữ chính đã là tên phim) | **Barlow Condensed ExtraBold** | vàng `#F5B82E` |
| Nhãn số năm (« 43 ANNI DOPO »), góc trên | **Barlow Condensed ExtraBold** | chữ `#161513` trên nền vàng `#F5B82E` |

- Không chữ chính màu vàng viền đen, không viền đỏ, không mũi tên.
- Chữ không đè lên mặt người.
- Để trống góc dưới bên phải cho ô thời lượng của YouTube.
- Làm thumbnail trong ChatGPT theo 2 bước (cập nhật 22/12/2026): tạo ảnh không chữ, rồi gửi 2 file font trong `thumbnail-font/font/` để nó ghép chữ bằng Python. Prompt cả hai bước ở `thumbnail-font/prompt_chatgpt_thumbnail.md`.
- Trước khi đăng: soát từng chữ và dấu, so gương mặt với ảnh gốc, và thu nhỏ ảnh xem chữ chính còn đọc được không.
- Dự phòng: `thumbnail-font/ghep_chu.py` ghép chữ bằng font thật lên ảnh không chữ.
