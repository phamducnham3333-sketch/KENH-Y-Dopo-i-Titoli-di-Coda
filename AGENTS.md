# AGENTS.md: luật làm video KÊNH Ý «Dopo i Titoli di Coda»

Đọc file này trước khi đụng vào bất kỳ tập nào. Mọi luật ở đây đã được chủ kênh duyệt; không tự ý đổi.
Kênh YouTube tiếng Ý: diễn viên các phim truyền hình Ý cũ giờ ra sao. Giọng đọc ElevenLabs, ảnh thật, dựng bằng Python.

## 0. Cách làm việc với chủ kênh

- Trả lời tiếng Việt, ngắn gọn. Chủ kênh không muốn bị hỏi chi tiết nhỏ: tự quyết theo luật dưới đây rồi báo.
- Khi chủ kênh nói «trao đổi», «làm ảnh trước», «duyệt trước»: chỉ gửi ảnh tĩnh/đề xuất, KHÔNG dựng video cho đến khi được đồng ý.
- Mỗi góp ý của chủ kênh thành luật: ghi vào mục «Nhật ký luật» cuối file này, sửa `brand/brand.json` hoặc engine, và thêm test trong `tests/test_rules.py`. Không sửa riêng một tập rồi quên.
- Nhận diện ảnh chỉ bằng tên file, chú thích, logo phim, trang phục. Không dùng nhận dạng khuôn mặt. Ảnh không chắc là ai: hỏi chủ kênh, không đoán.

## 1. Quy trình một tập

1. Chủ kênh gửi bảng phân cảnh `.xlsx` (tab Nhân vật / Cảnh dựng / Hướng dẫn) và giọng đọc `.mp3`. Ảnh: tự tìm và tải
   (bài báo Ý có chú thích tên người, poster mymovies, ảnh stock giấy phép mở qua Openverse); chủ kênh gửi zip thì dùng zip.
   Ghi nguồn từng ảnh vào `episodes/<tập>/credits.json`; ảnh CC BY phải ghi tác giả trong mô tả (`credits_mo_ta.txt`).
2. `python scripts/import_xlsx.py <bảng.xlsx> episodes/<tập>/source.json` (đọc cả dạng cũ và dạng «mỗi dòng 1 ảnh»).
3. Ảnh vào `episodes/<tập>/assets/`, audio vào `episodes/<tập>/audio_local/` (không commit).
4. `python scripts/cut_points.py episodes/<tập>/audio_local/voice.mp3`: mốc cắt cảnh đặt trong khoảng lặng, không cắt giữa câu.
5. Viết `episodes/<tập>/design.json` (thiết kế riêng của tập, mục 9) và `storyboard.json`
   (mẫu: `episodes/i-ragazzi-della-3c/build_storyboard.py` sinh storyboard từ bảng + danh sách ảnh từng dòng).
6. `python scripts/preflight.py episodes/<tập>/storyboard.json`: phải 0 lỗi; cảnh báo đọc hết và ghi lý do vào `note`.
7. `python scripts/review_sheet.py episodes/<tập>/storyboard.json out/<tập>_review`: bảng soát ảnh (số dòng, người theo
   chú thích nguồn, chữ). Gửi chủ kênh xem để bắt nhầm người trùng tên.
8. Bản nháp: `python -m engine.render <storyboard> --out out/<tập>-nhap.mp4 --draft` (720p, góc dưới phải ghi số dòng).
9. Bản cuối: `python -m engine.render episodes/<tập>/storyboard.json --out out/<ten-file>.mp4`
10. `python scripts/qa_check.py out/<ten-file>.mp4 --storyboard episodes/<tập>/storyboard.json`: phải 0 lỗi.
11. `python scripts/report.py episodes/<tập>/storyboard.json out/<ten-file>.mp4 > episodes/<tập>/report.md`.
12. `python -m pytest -q tests` trước mỗi commit.

**Mỗi tập dựng làm 2 lần** (chủ kênh 07/12): dựng nửa đầu (`--end` = mốc cắt cảnh gần giữa tập), gửi duyệt, sửa xong mới dựng nửa sau (`--start`).
Thử nghiệm kiểu mới thì dựng 2 phút đầu trước. Đổi bố cục/nhãn thì gửi ảnh tĩnh duyệt trước khi dựng lại.

## 2. Nhận diện (chi tiết: `brand/README.md`, số liệu: `brand/brand.json`)

- 1920×1080, 30 fps, h264 crf 18, aac 192k. Đỉnh âm ≤ -1 dB (engine có limiter).
- Nền nhung đỏ bordeaux toả tròn (#5E1C22 → #1C070A), hạt nhẹ. **Không có khung vàng quanh màn hình.**
- Ảnh đặt trên nền nhung: viền ngà #ECDEBA 10 px.
- Màu: vàng chữ #D6AF5A, vàng hộp/đường #C9A14A, vàng tối #8A6E34, ngà #ECDEBA, nhãn bordeaux #6B1E23, mực #280A0E.
- Font (chỉ font của kênh trong `brand/fonts/`):
  - Playfair Display ExtraBold: tên người, số lớn, tiêu đề.
  - Lora Medium: vai diễn, chú thích, dòng chữ đánh máy.
  - Lora Italic 50 px: câu trích dẫn.
  - Anton: chỉ dùng cho thumbnail.
- Chữ nhỏ nhất 40 px (engine báo lỗi nếu nhỏ hơn). Số luôn dùng kiểu số thẳng hàng (OpenType `lnum`), engine bật sẵn.

## 3. Chuyển động ảnh

- Ảnh trên nền nhung (poster, ảnh dọc, ảnh nhỏ, thẻ tên, ảnh ghép xưa/nay, versus) **luôn đứng im**.
- Ảnh tràn màn hình (tỉ lệ ≥ 1.3) chỉ chuyển động khi hiện ≥ 3 giây. Hiện dưới 3 giây: đứng im.
- Ảnh tràn chuyển động luân phiên: zoom in, pan trái, zoom out, pan phải, pan lên, pan xuống.
  Biên độ 10% với ảnh ≥ 950 px rộng, 6% với ảnh nhỏ hơn. Resize subpixel, không được rung.
- Chuyển cảnh: hoà 0.25 s giữa cảnh, 0.3 s giữa các ảnh trong một cảnh.

## 4. Bố cục (engine/layouts.py)

| Bố cục | Dùng khi | Cách hiện |
|---|---|---|
| `shots` | ảnh minh hoạ theo lời đọc | 1 ảnh hoặc chuỗi ảnh, luật chuyển động mục 3 |
| `portrait_text` | ảnh dọc + chữ (ngày tháng, sự kiện) | A: ảnh trái chữ phải, B: ngược lại, **luân phiên A/B**. Ảnh đứng im 700×900. Dòng 1 Lora Medium 92 đánh máy 18 ký tự/s; vạch vàng; dòng 2 Playfair ExtraBold 270 trồi lên sau khi tiếng gõ dứt + 0.25 s |
| `counter` | con số lớn | số chạy, dừng ở 1.65 s cùng tiếng tick; nhãn mờ dần hiện sau, không âm thanh |
| `then_now` | xưa và nay | 2 ô ảnh đứng im trượt vào, nhãn hộp #6B1E23 |
| `quote` | câu nói | Lora Italic 50 đánh máy 22 ký tự/s |
| `versus` | A hay B? | tiêu đề có «?» vàng, 2 ô ảnh viền ngà, không có chữ «o» giữa hai ảnh, sau đó ảnh lớn |
| `like` | kêu gọi thích | chuỗi ảnh + nhãn «MI PIACE» |
| `name_card` | lần đầu giới thiệu một diễn viên | **chỉ ảnh của đúng người đó** (`solo: true`), viền ngà, A/B luân phiên; cả khối trượt từ trái 40 px + mờ dần 0.5 s, một tiếng whoosh |
| `caption` (chờ duyệt) | chữ đè ảnh: `style` tag (nhãn góc trên trái), band (dải dưới; ảnh trên nền nằm gọn phía trên dải), question (câu hỏi lớn, «?» vàng) | tag/band đánh máy + `sfx_typewriter_line`; question trồi lên + whoosh |
| `grid` (chờ duyệt) | 2–4 ô ảnh viền ngà + tiêu đề | ô hiện lần lượt cách 1.5 s, mỗi ô một whoosh, ảnh đứng im |
| `memoriam` (chờ duyệt) | chỉ người đã mất | ảnh chuyển dần đen trắng; ảnh đóng khung thì nằm bên phải, IN MEMORIA + tên + năm nằm bên trái cạnh ảnh (không bao giờ đè lên ảnh); ảnh tràn thì IN MEMORIA đánh máy góc phải, tên + năm trượt vào sau khi tiếng gõ dứt; nhạc hạ 0.07 |
| `end_screen` (chờ duyệt) | 20 s cuối tập | tên kênh + ISCRIVITI, hai ô cho phần tử end screen YouTube, vòng tròn nút đăng ký, nền ảnh mờ |

Tên dài trên thẻ tên tự thu nhỏ cho vừa (không dưới 64 px). Chữ trên màn hình phải khớp đúng cột chữ của bảng phân cảnh (preflight kiểm). `portrait_text` có thể tách dòng bằng `line1`/`line2`.

## 5. Âm thanh hiệu ứng (brand/sfx/)

- **Không bao giờ hai hiệu ứng kêu chồng nhau.** Engine đo đoạn nghe được (> -40 dB) của từng tiếng và từ chối dựng nếu chồng.
- Chữ đánh máy: `sfx_typewriter_line`, cắt đúng bằng thời gian gõ + mờ 0.12 s (bỏ đoạn lặng đầu).
- Số chạy: `sfx_counter_tick` (lệch -0.13 s để tick khớp lúc số dừng). Chữ bên dưới số: không âm thanh.
- Chữ/khối trượt vào: `sfx_text_whoosh` (lệch -0.10 s, âm lượng 0.6).
- Nếu hai thành phần hiện cùng lúc thì cho hiện thành một khối, một tiếng. Hai thành phần khác nhau thì hiện lần lượt, mỗi cái một tiếng, không chồng.
- Không dùng tiếng «ding». Không dùng `sfx_typewriter_key` (tiếng từng phím).

## 6. Nhạc nền

- Precious Memories (Shane Ivers, CC BY 4.0), ghi credit trong mô tả video. Không bao giờ dùng nhạc phim gốc.
- Âm lượng: 0.12 dưới giọng; 0.30 ở phần mở đầu và 20 s cuối; 0.07 ở cảnh tưởng niệm (`memoriam`). Lặp có hoà 2.5 s.
- File nhạc đặt tại `episodes/<tập>/audio_local/precious-memories.mp3` (không commit).

## 7. An toàn nội dung (preflight chặn)

- Không ảnh con cái, vợ/chồng của diễn viên (đánh dấu `"family": true` nếu lỡ có, preflight chặn).
- Không ảnh do AI tạo/khôi phục/nâng cấp/tô màu (tên file có «khôi phục», «phục hồi», «restored», «upscale»… bị chặn; đánh dấu `"ai": true` nếu biết).
- Không logo Rai/Mediaset/Canale 5/Italia 1, không watermark, chữ ký, ảnh ghép «ieri e oggi» của trang khác: phải `crop` bỏ (`"logo": true` đánh dấu ảnh cần cắt).
- Clip phim gốc tối đa 5 s, tắt tiếng.
- Không bao giờ làm người còn sống trông như đã mất: không đen trắng, không nến, không «In memoria». Đen trắng (`"bw": true`) và `memoriam` chỉ cho người đã mất theo tab Nhân vật.
- Không nội dung chính trị.
- 3 giây đầu phải có khuôn mặt diễn viên.

## 8. Xuất bản

- Tên file: chữ thường, không dấu, nối bằng gạch ngang, ví dụ `elisa-di-rivombrosa-che-fine-hanno-fatto-gli-attori-oggi.mp4`.
- Tập đầy đủ (`"full_episode": true`): end screen 20 s ở cuối (bố cục chưa thiết kế: phải gửi chủ kênh duyệt trước).
- Thumbnail theo `brand/README.md` mục Thumbnail (Anton, ảnh trước/sau, câu móc trong hộp vàng).

## 8b. Chọn ảnh theo năm

Bảng ghi ảnh diễn viên «năm 1987» mà diễn viên ít ảnh năm đó: lấy ảnh bất kỳ trong cùng thập niên (1980–1989), ưu tiên ảnh to, nét, có thể tràn màn hình.
Chỉ bắt buộc đúng năm khi lời đọc nói về một sự kiện của chính năm đó (nhận giải, đám cưới, vai đầu tiên…).
Luôn ưu tiên ảnh khổ lớn (≥ 1600 px) để tràn màn hình; ảnh nhỏ trên nền nhung chỉ khi không còn ảnh nào khác.
`fill` chỉ dùng cho ảnh thật sự nét: ảnh mờ/phóng to mà cắt khung thì vỡ hạt, để trên nền nhung còn hơn (xem ảnh tĩnh trước).

## 9. Mỗi tập một thiết kế riêng (chống «reused content»)

Nhận diện kênh (màu, font, các bố cục đã duyệt) giữ nguyên. Những thứ đổi theo từng tập nằm trong `design.json`:
`motion_seed` (không trùng), `motion_order` (hoán vị 6 kiểu đã duyệt), `crossfade_sec` (0.25–0.6), `velvet_grain`,
`first_side` (thẻ tên bắt đầu A hay B), `caption_default`, `motif` (hoạ tiết bám chủ đề tập: chỉ là ĐỀ XUẤT, dựng khi chủ kênh duyệt).
`scripts/check_design.py` (preflight tự chạy) bắt buộc khác ≥ 3 trường so với từng tập trong 3 tập gần nhất.

Trong một tập: hai ảnh liền nhau không cùng chuyển động; ảnh dùng lại phải đổi khung cắt hoặc kiểu chuyển động (engine tự làm).

## 10. Lỗi phải tự kiểm (preflight/QA, rút kinh nghiệm chung)

| Lỗi | Cách chặn |
|---|---|
| Chữ không khớp bảng phân cảnh | so từng ký tự với cột chữ của dòng (`text_row` nếu thẻ tên dời sang dòng khác) |
| Tên người hiện trước khi lời đọc nhắc tới | thẻ tên đặt ở dòng lời đọc nhắc họ hoặc tên vai; preflight cảnh báo nếu chưa nhắc |
| Số trên màn hình khác lời đọc | mọi số phải có trong lời đọc ±2 dòng (cả dạng chữ tiếng Ý: «sessantadue») |
| Chữ giữ chỗ còn sót («[...]», TODO) | preflight chặn |
| Một ảnh giữ quá 10 s | preflight cảnh báo, tách thêm ảnh |
| Nhầm người trùng tên, xưa/nay là hai người | không kiểm bằng code: xem `review_sheet`, chủ kênh duyệt |
| Nhạc/tiếng gốc lọt vào clip | clip luôn tắt tiếng, ≤ 5 s; QA chỉ cho 1 luồng tiếng (giọng + nhạc nền + sfx) |
| Không bao giờ cắt audio theo phụ đề CapCut | mốc cắt chỉ lấy theo khoảng lặng thật của audio |

## Nhật ký luật (góp ý của chủ kênh → luật)

| Ngày | Góp ý | Luật |
|---|---|---|
| 07/12/2026 | Ảnh poster nhỏ bị rung/chuyển động | Ảnh trên nền nhung luôn đứng im; resize subpixel |
| 07/12/2026 | «Số 0 ở giữa 2 ảnh để làm gì?» | versus không có chữ «o» giữa hai ảnh |
| 07/12/2026 | Ảnh lớn hiện lâu không chuyển động, ảnh hiện ngắn lại chuyển động | Ảnh tràn ≥ 3 s mới chuyển động, chu kỳ 6 kiểu |
| 07/12/2026 | Người có tên thì dùng thẻ tên | name_card, chỉ ảnh của đúng người đó |
| 07/12/2026 | Bỏ khung vàng ngoài cùng | `screen_frame: false` |
| 07/12/2026 | Hai bố cục ảnh dọc + chữ dùng luân phiên, chữ đánh máy, dùng font kênh | portrait_text A/B, typewriter, font trong brand/fonts |
| 07/12/2026 | Chữ quá bé, không cân đối | chữ tối thiểu 40 px, dòng lớn 270 px |
| 07/12/2026 | Chữ đánh máy dùng `sfx_typewriter_line` | một tiếng cho cả dòng, cắt theo thời gian gõ |
| 07/12/2026 | Âm thanh không được ra cùng lúc | kiểm tra chồng âm trong engine, chặn khi dựng |
| 07/12/2026 | Số chạy chỉ dùng `sfx_counter_tick`, chữ dưới không âm thanh | counter: tick, nhãn im lặng |
| 07/12/2026 | Thẻ tên: trượt và mờ dần, cả khối một lần | name_card trượt 40 px + mờ 0.5 s, một whoosh |
| 07/12/2026 | Tham khảo quy chuẩn kênh Pháp nhưng kênh Ý phải sáng tạo riêng | chỉ lấy bài học chung: design.json mỗi tập + check_design, chống lặp chuyển động, kiểm tên/số theo lời đọc, chữ giữ chỗ, bản nháp có số dòng, bảng soát ảnh, báo cáo; không lấy màu, font, bố cục của kênh Pháp |
| 07/12/2026 | «Sao không tự tìm ảnh mà bắt tao tìm?» | tự tìm và tải ảnh cho từng dòng (báo Ý có chú thích, poster, stock giấy phép mở), chỉ hỏi chủ kênh khi thật sự không có ảnh |
| 07/12/2026 | Ảnh theo năm: ít ảnh thì lấy trong cùng thập niên, chỉ sự kiện cụ thể mới cần đúng năm | mục 8b |
| 07/12/2026 | Nhãn chữ che mặt người, kéo dài sang dòng khác | nhãn ở vùng phụ đề (giữa, sát đáy), chỉ hiện trong dòng có chữ; test `test_caption_label_stays_in_its_row` |
| 07/12/2026 | Ảnh nhỏ trên nền nhung quá nhiều | ưu tiên ảnh phim khổ lớn; ảnh dọc/vuông đủ nét dùng `fill` cắt khung 16:9 quanh mặt |
| 07/12/2026 | Mỗi tập chia 2 lần dựng | nửa đầu → duyệt → nửa sau |
| 07/12/2026 | Chữ tưởng niệm đè lên ảnh; ảnh lặp nhiều; quá nhiều stock; đoạn nói tuổi dùng lại ảnh lúc đầu | memoriam: chữ cạnh ảnh; mỗi người dùng ảnh khác nhau cho thẻ tên / tưởng niệm; dòng bảng ghi «CŨ + STOCK» ưu tiên ảnh phim; đoạn nói tuổi/về sau dùng ảnh về sau nếu tìm được |
| 07/12/2026 | Nhãn đè lên chân poster; hộp nhãn vẽ đủ dài trước khi chữ gõ xong | ảnh/poster đóng khung dời lên trên nhãn, không chồng; hộp dài theo phần chữ đã gõ; test `test_tag_label_never_covers_framed_poster` |
| 19/12/2026 | Quy chuẩn v3 thay mục 2–4 cho tập dùng `version: 3` | Theo `docs/quy-chuan-v3/QUY_CHUAN_DUNG_KENH_Y.md`, nền bê tông tối, ô chữ đặc, Merriweather và Atkinson Hyperlegible Bold, cỡ tối thiểu 44 px, vai 104 px, tên 72 px. Cắt thẳng, chớp trắng hai khung giữa chương. Ảnh tĩnh tối đa 7 giây, chỉ đẩy nhẹ ảnh tràn 3–5%, không lia. |
| 19/12/2026 | Hook C và thẻ vai | Ghi hook vào design.json. Mỗi người một ảnh viền riêng, tên và vai bên dưới, lật theo từng người. Thẻ NEL RUOLO DI đặt ảnh bên phải 52%. Poster và ảnh rộng dưới 1000 px đặt trên nền bê tông. |
| 22/12/2026 | Vacanze di Natale v10, nháp phần 1 | Đọc cột theo hàng tiêu đề, ghi chú tiếng Việt chỉ dùng khi dựng. Giữ màu gốc, không chuyển người sống sang đen trắng. Không nhạc, tránh chồng hiệu ứng. Kiểm tra bản nháp bằng qa_check.py --draft, bản cuối giữ chuẩn 1080p. |
| 22/12/2026 | Vacanze v11, nháp v2 | Mẫu A dùng ô 480×330, tên 44 px, vai 48 px. Chỉ lật bốn ô người còn sống. Giữ đúng mốc bản đầu, ảnh suốt cảnh trừ sáu đồ họa. Cỡ ảnh theo CSV, nền phụ là chính ảnh mờ 40 px, sáng 45%. Không phóng chủ thể quá 2 lần, ảnh tràn tối đa 1,5 lần. |
| 22/12/2026 | Chữ nhỏ gọn, không đè mặt | Nhãn 44 px trên nền 88%, lề 96 px. Trích dẫn 48 px và tên 36 px. Thẻ vai 44/88/56 px. Chỉ nháp có số cảnh góc trên phải 28 px, độ đục 60%. Soát khung giữa từng cảnh trước khi giao. |
| 22/12/2026 | Vacanze v12, duyệt khung trước khi dựng toàn tập | Dùng ảnh 83 cho ô Brega ở cả hai nhịp, ưu tiên giữ đủ mặt bằng khung nền mờ. Kiểm bảng ký tự của font cho mọi chữ trong bảng. Dùng Merriweather cùng cỡ cho mũi tên thiếu ở Atkinson. Tọa độ địa danh và mặt nạ đất liền phải dùng chung phép chiếu, thử Bergamo và Roma trước khi giao. |
| 22/12/2026 | Bản toàn tập Vacanze | Cảnh 44 hiện trọn hình nước Ý, Bergamo ở 1/3 trên, chấm vàng bán kính 24 px, nhãn ngay bên phải. Cảnh 140 lấy người đeo kính bên phải theo xác nhận chủ kênh. Chấp nhận tóc ở mép ảnh 19. Không thêm nhạc, không số cảnh. |
