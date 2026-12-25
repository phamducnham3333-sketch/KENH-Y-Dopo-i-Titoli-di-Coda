# Lệnh cho Codex: dựng tập « Fantaghirò » (cảnh 1–163, 00:00 → hết voice, khoảng 15:29)

Repo `phamducnham3333-sketch/KENH-Y-Dopo-i-Titoli-di-Coda`.

## 1. Đầu vào và code
- Đầu vào: nhánh `claude/project-thread-k4q9pg`, thư mục `episodes/fantaghiro/`:
  - `bang_dung.csv` (UTF-8): **bảng dựng, thắng mọi luật chung**. Mỗi dòng là một ảnh hoặc một màn đồ hoạ. Cột: `canh, tu, den, file_anh, bo_cuc, chu_tren_hinh, nghia_chu, chu_hien_tu, ghi_chu, loi_doc, nghia_loi_doc`.
  - `images/`: ảnh và `4.mp4`. Chỉ dùng đúng file ghi trong bảng.
  - `voice.srt`: phụ đề khớp voice, chỉ để căn chữ. Không vẽ phụ đề lên hình.
- Voice: chủ kênh gửi file, đặt ở `episodes/fantaghiro/audio_local/voice.mp3`, không commit. So với `voice.srt`: tiếng cuối cùng phải ở khoảng 15:29. Lệch quá 0,3 giây thì dừng và báo.
- Nhánh làm việc: tạo `ban-nhap/fantaghiro` từ `ban-nhap/vacanze-full` (có font, `engine/v3.py`, `engine/vacanze.py`). Lấy thêm từ nhánh đầu vào: `episodes/fantaghiro/`, `docs/quy-chuan-v3/QUY_CHUAN_DUNG_KENH_Y.md`, `episodes/vacanze-di-natale/images/12a.jpg` và `episodes/vacanze-di-natale/sua_bo_cuc/` (có `code/bocuc.py`, `code/render_bocuc.py` và ảnh mẫu `bo-cuc-mau/`).
- Code bố cục đã được duyệt là `bocuc.py`. Tái dùng cho tập này, bỏ các số cảnh viết cứng của Vacanze.
- Luật: `QUY_CHUAN_DUNG_KENH_Y.md` bản v3. Chỗ nào `AGENTS.md` khác (nền bordeaux, Playfair, viền ngà, lia ảnh, chữ đánh máy) thì **theo quy chuẩn v3**.

## 2. Bố cục
Số ở đầu cột `bo_cuc` là số kiểu trong `bo-cuc-mau/00_tong_hop_bo_cuc.jpg` và `bo_cuc_mau.md`. Các kiểu thêm cho tập này:
- **1 Mở đầu A3** (cảnh 2): mẫu `docs/quy-chuan-v3/mo-dau/mo_dau_A3.jpg`. Ảnh cũ như ảnh in đặt nghiêng góc trái, câu hỏi bên dưới, ảnh hôm nay bên phải. Hai người đều đang sống: để màu gốc.
- **4b Ảnh dọc giữa, không chữ**: ảnh cao đủ 1080 px, đặt giữa, hai bên là nền bê tông tối của kênh. Không nền mờ, không viền.
- **4c Ảnh nhỏ đóng khung** (42, 90, 103, 134, 151): ảnh gốc rất nhỏ, đặt trong khung viền kem giữa nền bê tông, phóng tối đa 2,8 lần, không phủ kín.
- **5 và 6 Hai ảnh**: hai khung riêng cách xa, chữ nằm dưới từng khung. Dấu « / » trong cột chữ ngăn chữ của hai khung. Ở cảnh 32, « · 1977 » là năm chung cho cả hai.
- **2 Thẻ vai**: « NEL RUOLO DI · VAI · Tên ». Ảnh nửa phải, chữ bên trái, dòng cuối « Canale 5 · <năm> »: 1991 cho Romualdo, Strega Bianca, il Re, Carolina, Fantaghirò; 1992 cho Strega Nera; 1993 cho Xellesia và Tarabas.
- **13 Tưởng niệm** (37, 83, 121, 124, 127, 129): đen trắng từ khung đầu. Không nến, không « In memoria ».

## 3. Luật cứng
- **Chỉ 64 cảnh có chữ.** Ô `chu_tren_hinh` trống thì để hình trơn. KHÔNG tự thêm chữ, tên, năm hay nhãn. Chữ chép y nguyên tiếng Ý, không đưa tiếng Việt lên hình.
- Chữ không bao giờ chạm vùng đầu (đỉnh tóc tới cằm), kiểm ở khung đầu, giữa, cuối cảnh. Chữ trên ảnh nằm trên ô đặc. Không chữ nào dưới 44 px.
- Câu nói hiện cả câu một lần, tên người nói màu vàng. Kiểu 7 mà ô chữ chạm mặt thì chuyển sang 8 hoặc 9.
- Không cắt mất trán, mắt, mũi, miệng, cằm của người được nói tới. Ảnh nhóm giữ đủ các đầu. Không nhận dạng khuôn mặt: theo bảng, không chắc thì ghi vào báo cáo.
- Ghi chú « Cắt trước … x0,y0,x1,y1 » là tỉ lệ theo ảnh gốc: cắt vùng đó trước (bỏ logo, viền, người thừa) rồi mới đặt vào bố cục.
- Ảnh cũ nhỏ: phóng bằng Lanczos, có thể làm nét nhẹ. KHÔNG dùng AI để phục hồi, tô màu hay vẽ thêm.
- Người còn sống không bao giờ bị chuyển sang đen trắng. Ảnh gốc vốn đen trắng thì giữ nguyên.
- Chuyển động: khoảng 1/3 số ảnh đẩy vào nhẹ 3–5%, còn lại đứng yên, không lia. Ảnh hiện trên 7 giây (21, 29, 82, 139, 146, 147, 153, 159) thì luôn đẩy nhẹ, trừ ảnh nhóm 82 đứng yên.
- Cắt thẳng giữa các cảnh. Chớp trắng 2 khung ở đầu các cảnh mở chương: 7, 30, 50, 66, 85, 99, 115, 131, 154.
- Mốc `tu` – `den` đã khớp voice và nối liền nhau: không đổi. Cảnh 163 giữ đến hết voice.
- Cảnh 131–132 và 143–144: một ảnh giữ liền, không cắt, không khởi động lại chuyển động.

## 4. Vài cảnh cần để ý
- **1:** 1a hiện 1,5 giây có « 35 ANNI DOPO », cắt thẳng sang 1b không chữ.
- **4:** `4.mp4` tắt tiếng, phủ kín, hết video thì cắt sang `4.jpg`.
- **10:** số 6,5 đếm lên; **109:** số 18 đếm lên. Đếm trong khoảng 1 giây rồi đứng yên. Ở 109 phải còn chữ « la denuncia ».
- **36:** hai mốc « dicembre 1991 » và « marzo 1992 », mốc sau màu vàng.
- **70:** bản đồ Đức – Ý, chấm vàng ở Calabria (38,9° B, 16,6° Đ) và Mayen (50,33° B, 7,22° Đ). **101:** Berna (46,95° B, 7,45° Đ; nhãn « Svizzera »), Parigi (48,86° B, 2,35° Đ), Roma (41,90° B, 12,50° Đ), đường vàng vẽ dần. Đất màu kem, biển tối: kiểm Roma nằm ở bờ tây nước Ý.
- **74:** ba vòng tròn « sorella » nối với một vòng « Mario ». Chỉ chữ, không ảnh.
- **135 và 154:** cùng một thiết kế. 135 hiện « E il secondo sogno? ». 154 hiện lại đúng khung đó, đến 14:37.5 lời đáp « diventare suora » hiện ra màu vàng. Không để lộ lời đáp sớm hơn.
- **52:** câu nói chỉ hiện trên 52b, luôn kèm tên Brigitte Nielsen. Ảnh Stallone không có chữ.
- Mũi tên « → » và « ↔ »: font thiếu ký tự thì vẽ bằng hình, không để ô vuông.

## 5. Tiếng
Voice giữ nguyên, thêm hiệu ứng nhẹ như bản Vacanze (tiếng trượt khi hiện chữ, tiếng đếm số). Không nhạc nền, không tiếng máy chữ. Đỉnh âm ≤ -1 dB.

## 6. Bước 1: gửi khung tĩnh rồi DỪNG
1. Tạo `storyboard.json` và `design.json` (`"hook": "A3"`, `reuse_ok` cho 1a/163, 1b/2, 112a ở 111/112, 132 ở 131/132, 143-144). Chạy `preflight` và test.
2. Xuất khung tĩnh cho cả 185 dòng, ghép bảng 12 ô mỗi file, mỗi ô rộng ít nhất 640 px, ghi số cảnh và mốc giờ dưới ô. Cảnh có chữ thì lấy lúc chữ đã hiện.
3. Kèm khung 1920×1080 của: 1a, 2, 8, 10, 27, 34, 70, 74, 83, 101, 113, 129, 134, 154, 158.
4. Tự nhìn từng ô theo mục 3 và sửa trước khi gửi.
5. Đẩy lên nhánh `ban-nhap/fantaghiro`, thư mục `ban-nhap/fantaghiro/khung-duyet/`, gửi link. **Dừng, chờ chủ kênh duyệt. Chưa xuất video.**

## 7. Bước 2: chỉ làm khi chủ kênh đã duyệt
1. Dựng 1920×1080, 30 fps, H.264, AAC. Xuất 2 file độc lập, mỗi file dưới 95 MB:
   - `fantaghiro-A.mp4`: 00:00 → 08:11.3 (hết cảnh 84)
   - `fantaghiro-B.mp4`: 08:11.3 → hết voice
2. Kiểm: `qa_check` 0 lỗi, giải mã hết hai file, chỗ nối A/B không hụt hay lặp hình và tiếng, soát khung đầu và khung cuối mọi cảnh.
3. Đẩy lên `ban-nhap/fantaghiro/`, kèm `report.md` ngắn. Gửi link raw từng file.
