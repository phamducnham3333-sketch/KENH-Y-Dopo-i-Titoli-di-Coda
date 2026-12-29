# Lệnh cho Codex: dựng tập 5 « Il ciclone » (cảnh 1–184, khoảng 15:29)

Repo `phamducnham3333-sketch/KENH-Y-Dopo-i-Titoli-di-Coda`.

## 1. Đầu vào và code
- Đầu vào: nhánh `claude/project-thread-uun8iu`, thư mục `episodes/il-ciclone/`:
  - `bang_dung.csv` (UTF-8): **bảng dựng, thắng mọi luật chung**. 202 dòng, mỗi dòng là một ảnh, một video hoặc một màn đồ hoạ. Cột: `canh, phan, tu, den, file_anh, bo_cuc, chu_tren_hinh, nghia_chu, ghi_chu, loi_doc, nghia_loi_doc`.
  - `images/`, `video/1.mp4`, `video/40.mp4`: chỉ dùng đúng file ghi trong bảng. Tên file không phải lúc nào cũng trùng số cảnh: cảnh 94 dùng `101.jpg`, cảnh 101 dùng `94.jpg`, cảnh 181 dùng `31.jpg`. Đó là cố ý, không sửa.
  - `il-ciclone_phan1_phude.srt` … `phan4`: phụ đề từng phần, chỉ để đối chiếu tiếng. Không vẽ phụ đề lên hình.
- **Voice là 4 file**, chủ kênh gửi, đặt ở `episodes/il-ciclone/audio_local/voice_p1.mp3` … `voice_p4.mp3`, không commit.
- **Mốc `tu` – `den` tính riêng từng phần**, phần nào cũng bắt đầu từ 00:00. Mốc toàn tập = mốc trong bảng + tổng thời lượng thật của các file voice đứng trước. Tiếng cuối của mỗi phần phải ở khoảng:

| Phần | Cảnh | Tiếng cuối |
|---|---|---|
| 1 | 1–48 | 04:09.6 |
| 2 | 49–88 | 03:36.0 |
| 3 | 89–142 | 04:14.9 |
| 4 | 143–184 | 03:28.8 |

  Lệch quá 0,3 giây thì dừng và báo. Cảnh cuối mỗi phần giữ hình đến hết file voice của phần đó.
  Nếu chủ kênh gửi một file voice liền thì tìm chỗ nối giữa các phần bằng SRT, ghi 3 mốc nối vào báo cáo.
- Nhánh làm việc: tạo `ban-nhap/il-ciclone` từ `ban-nhap/fantaghiro`, lấy thêm thư mục `episodes/il-ciclone/` từ nhánh đầu vào. Không đụng vào file của tập khác.
- Dùng lại `engine/fanta_bocuc.py`, `fanta_review.py`, `fanta_video.py`, `fanta_audio.py`, `fanta_verify.py`. Viết bản cho tập này, bỏ mọi số cảnh, mốc giờ và chữ « Canale 5 » viết cứng của Fantaghirò.
- Luật: `docs/quy-chuan-v3/QUY_CHUAN_DUNG_KENH_Y.md` bản v3. Chỗ nào `AGENTS.md` khác thì **theo quy chuẩn v3**.

## 2. Bố cục
Số ở đầu cột `bo_cuc` là số kiểu trong `episodes/vacanze-di-natale/sua_bo_cuc/bo-cuc-mau/`. Lưu ý cho tập này:
- **1 Mở đầu B « La riconosci? »** (cảnh 1–3): cảnh 1 cận mặt, chỉ có câu hỏi, CHƯA nói tên. Cảnh 2 để trơn. Cảnh 3 mới lộ tên.
- **2 Thẻ vai**: thứ tự « NEL RUOLO DI », tên vai (VÀNG, to nhất, ≥ 104 px), gạch vàng, tên diễn viên (kem, ≥ 72 px), dòng « Il ciclone · 1996 » cách tên ít nhất 24 px.
- **3 Phủ kín**, **14 Ảnh nhóm phủ kín**: ảnh nhóm giữ đủ mọi cái đầu; không đủ chỗ thì đóng khung như 4c.
- **4 Ảnh dọc + chữ to**, **8/9 Câu nói một bên**: ảnh một bên cao hết khung, chữ một bên trên nền bê tông. Ảnh ngang thì cắt lấy người, không cắt đầu.
- **4b Ảnh dọc giữa**: cao đủ 1080 px, hai bên là nền bê tông tối. Không nền mờ, không viền.
- **4c Ảnh nhỏ đóng khung**: khung viền kem đều 4 cạnh giữa nền bê tông, không chữ.
- **4e Ảnh nhỏ đóng khung một bên + chữ**: như 4c nhưng ảnh nằm một bên, chữ to bên kia.
- **13 Tưởng niệm** (69): đen trắng từ khung đầu. Không nến, không « In memoria ».
- **16 Câu hỏi cho người xem** (181): ảnh cả dàn phủ kín, câu hỏi trong ô đặc ở đáy.
- Các kiểu nửa ảnh nửa chữ: đổi bên trái/phải xen kẽ. Không lật gương ảnh.

**Giới hạn phóng: tối đa 2,8 lần ảnh gốc, tính sau khi cắt**, áp cho mọi kiểu. Quá mức đó thì đóng khung nhỏ lại, đừng phóng cho vỡ. Riêng 184b được 3 lần. 35, 93, 167a rất nhỏ: chấp nhận khung nhỏ, không cố làm to.

## 3. Luật cứng
- **Chỉ 66 dòng có chữ.** Ô `chu_tren_hinh` trống thì để hình trơn. KHÔNG tự thêm chữ, tên, năm hay nhãn. Ngoại lệ duy nhất là dòng « Il ciclone · 1996 » trên thẻ vai. Chữ chép y nguyên tiếng Ý, không đưa tiếng Việt lên hình.
- Chữ không bao giờ chạm vùng đầu (đỉnh tóc tới cằm), kiểm ở khung đầu, giữa, cuối cảnh. Chữ trên ảnh nằm trên ô đặc. Không chữ nào dưới 44 px.
- Câu nói hiện cả câu một lần, cỡ khoảng 88 px, tên người nói màu vàng cách câu ít nhất 24 px. Đặt chữ theo đường chân chữ, không theo đỉnh dấu.
- Lời người kể (28, 87, 155): Merriweather nghiêng 400, cỡ khoảng 88 px.
- Không cắt mất trán, mắt, mũi, miệng, cằm của người được nói tới. Không nhận dạng khuôn mặt: theo bảng, không chắc thì ghi vào báo cáo.
- Ghi chú « Cắt trước: x0,y0,x1,y1 » là tỉ lệ theo ảnh gốc: cắt vùng đó trước rồi mới đặt vào bố cục. Các vùng này để bỏ logo, áo tắm, trẻ em, nên KHÔNG được nới ra.
- Quét 4 mép mọi ảnh: còn dải trắng, dải đen hay đường viền mảnh thì cắt nốt.
- KHÔNG dùng AI để phục hồi, tô màu, xoá logo hay vẽ thêm. Phóng bằng Lanczos, có thể làm nét nhẹ. Ảnh phim tối được nâng sáng nhẹ, không cháy da.
- Người còn sống không bao giờ bị chuyển sang đen trắng. Ảnh gốc vốn đen trắng thì giữ nguyên.
- Riêng Lorena Forteza (cảnh 162–180): không có chữ OGGI, không ghi tuổi hiện nay.
- Chuyển động: khoảng 1/3 số ảnh đẩy vào nhẹ 3–5%, mượt, còn lại đứng yên, không lia. Ảnh hiện trên 7 giây (46, 53, 58, 69, 104, 180) thì luôn đẩy nhẹ. Ảnh nhóm 62, 72, 154 cũng trên 7 giây: đẩy tối đa 2%, giữ đủ đầu. Đầu sát mép trên thì neo mép trên.
- Cắt thẳng giữa các cảnh. Chớp trắng 2 khung ở đầu các cảnh mở chương: 8, 32, 49, 73, 89, 107, 121, 143, 162, 181.
- Mốc `tu` – `den` nối liền nhau trong từng phần: không đổi, không khung đen.
- Cặp 96–97, 133–134, 165–166, 176–177: một ảnh giữ liền, không cắt, không khởi động lại chuyển động. Ở 133–134 ảnh đứng nguyên chỗ, chữ chỉ hiện từ đầu cảnh 134.

## 4. Vài cảnh cần để ý
- **1:** video tắt tiếng, chỉ dùng phần đầu cho đủ cảnh. Nâng sáng nhẹ. « LA RICONOSCI? » hai dòng ở vùng trống bên trái.
- **5:** ảnh bút nền trắng, để nguyên trong khung kem, câu hỏi bên kia.
- **40:** video tắt tiếng, cắt viền đen hai bên. Hết video thì giữ khung cuối đến hết cảnh. Nhãn ở góc trên, không đè người và không đè dòng chữ có sẵn trong video.
- **89:** câu nói không kèm tên người nói.
- **95a:** chỉ chữ « Novembre 2022 » trên nền bê tông.
- **148:** số 50 đếm lên khoảng 1 giây rồi đứng yên; phải đủ « Oltre 50 MILIARDI di lire ».
- **164:** bản đồ có Bogotá (4,71° B, 74,07° T) và Palma di Maiorca (39,57° B, 2,65° Đ), đường vàng vẽ dần từ Bogotá sang Palma. Đất màu kem, biển tối. Palma phải nằm trên đảo phía đông Tây Ban Nha: bản đồ thiếu đảo nhỏ thì vẽ chấm đúng toạ độ, không dời vào đất liền.
- **170, 174:** chữ nói năm của bài phỏng vấn, không phải năm chụp ảnh. Chép đúng nguyên văn.
- **182:** ảnh thumbnail của tập Fantaghirò, để nguyên cả khung, đứng yên, không vẽ nút.
- **184b:** giữ đến hết tiếng của phần 4.

## 5. Tiếng
Voice giữ nguyên tốc độ và cao độ. Bốn phần nối sát nhau, không thêm khoảng lặng. Hiệu ứng nhẹ như bản Fantaghirò (chữ hiện, đếm số), luôn nhỏ hơn voice. Không nhạc nền, không tiếng máy chữ. Đỉnh âm ≤ -1 dB.

## 6. Bước 1: gửi khung tĩnh rồi DỪNG
1. Tạo `storyboard.json` và `design.json` (`"hook": "B"`, `reuse_ok` cho 31/142/181 và bốn cặp 96/97, 133/134, 165/166, 176/177). Chạy `preflight` và test.
2. Xuất khung tĩnh cho cả 202 dòng, ghép bảng 12 ô mỗi file, mỗi ô rộng ít nhất 640 px, ghi số cảnh, phần và mốc giờ dưới ô. Cảnh có chữ thì lấy lúc chữ đã hiện.
3. Kèm khung 1920×1080 của: 1, 3, 5, 10a, 26, 28, 35, 40, 62, 69, 86a, 101, 107, 124, 134, 148, 157, 164, 167a, 173a, 181, 184b.
4. Tự nhìn từng ô theo mục 2, 3, 4 và sửa trước khi gửi.
5. Đẩy lên nhánh `ban-nhap/il-ciclone`, thư mục `ban-nhap/il-ciclone/khung-duyet/`, gửi link. **Dừng, chờ chủ kênh duyệt. Chưa xuất video.**

## 7. Bước 2: chỉ làm khi chủ kênh đã duyệt
1. Dựng 1920×1080, 30 fps, H.264 yuv420p, AAC. Xuất 2 file độc lập, mỗi file dưới 95 MB:
   - `il-ciclone-A.mp4`: phần 1 và 2 (cảnh 1–88)
   - `il-ciclone-B.mp4`: phần 3 và 4 (cảnh 89–184)
2. Hình trong video dùng chung hàm vẽ với khung đã duyệt.
3. Kiểm trên file MP4 thật: `qa_check` 0 lỗi, giải mã hết hai file, ba chỗ nối phần (1–2, 2–3, 3–4) không hụt hay lặp hình và tiếng, tiếng lệch hình không quá 0,1 giây, soát khung đầu, giữa, cuối mọi cảnh.
4. Đẩy lên `ban-nhap/il-ciclone/`, kèm `report.md` ngắn và bảng ghép khung giữa cảnh lấy từ MP4. Gửi link raw từng file. Không đăng YouTube.
