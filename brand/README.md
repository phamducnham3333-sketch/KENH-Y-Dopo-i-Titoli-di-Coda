# Nhận diện KÊNH Ý «Dopo i Titoli di Coda»

Bộ nhận diện từ tập 1 của chủ kênh, cộng các sửa đổi đã duyệt ngày 07/12/2026. Số liệu máy đọc nằm ở `brand.json`;
file này là bản giải thích cho người. Hai file phải luôn khớp nhau.

## Màu

| Tên trong brand.json | Mã | Dùng cho |
|---|---|---|
| bg_center | #5E1C22 | tâm nền nhung |
| bordeaux_dark | #1C070A | rìa nền nhung |
| bordeaux | #6B1E23 | hộp nhãn (2003 / OGGI…) |
| gold | #D6AF5A | chữ vàng, số lớn, dấu «?» |
| gold_box | #C9A14A | hộp, vạch vàng |
| gold_line2 | #8A6E34 | đường vàng tối |
| ivory | #ECDEBA | chữ ngà, viền ảnh 10 px |
| ink | #280A0E | chữ trên nền vàng |

## Font (`fonts/`, file gốc của chủ kênh)

- Playfair Display ExtraBold (`PlayfairDisplay-VF.ttf`, biến thể ExtraBold): tên người, số, tiêu đề.
- Lora Medium (`Lora-VF.ttf`): vai diễn, chú thích, dòng đánh máy.
- Lora Italic (`Lora-Italic-VF.ttf`), 50 px: câu trích dẫn.
- Anton (`Anton-Regular.ttf`): chỉ thumbnail.
- Chữ trên video tối thiểu 40 px. Số dùng `lnum` (số thẳng hàng).

Cỡ chữ mặc định (px): tên 96, vai 52, trích dẫn 50, ảnh dọc dòng 1 92 / dòng 2 270, số đếm 220, nhãn số 54,
tiêu đề 88, nhãn 50, nhãn lưới 52, huy hiệu 40.

## Nền và khung

- Nền nhung bordeaux toả tròn, hạt nhẹ.
- **Không có khung vàng quanh màn hình** (bỏ ngày 07/12/2026; bản thiết kế tập 1 có khung, không dùng nữa).
- Ảnh đặt trên nền: viền ngà 10 px.

## Chuyển động, bố cục, âm thanh

Xem `AGENTS.md` mục 3–5. Tóm tắt: ảnh trên nền nhung đứng im; ảnh tràn màn hình ≥ 3 s mới chuyển động theo chu kỳ
zoom in / pan trái / zoom out / pan phải / pan lên / pan xuống; ảnh dọc + chữ và thẻ tên luân phiên A/B;
không hai hiệu ứng âm thanh chồng nhau.

## Nhạc

Precious Memories – Shane Ivers (silvermansound.com), CC BY 4.0. Credit trong mô tả:
`Music: "Precious Memories" by Shane Ivers – https://www.silvermansound.com – CC BY 4.0`.
Âm lượng 0.12 dưới giọng, 0.30 đầu video và 20 s cuối, 0.07 cảnh tưởng niệm. Không dùng nhạc phim gốc.

## Thumbnail

- Dải tiêu đề chữ Anton, ảnh trước (vai trong phim) / sau (hiện nay) của diễn viên, câu móc trong hộp vàng #C9A14A chữ mực #280A0E.
- Không logo đài, không ảnh AI/khôi phục, không ảnh con cái, không làm người còn sống trông như đã mất.

## Tên file

Chữ thường, không dấu, nối bằng gạch ngang: `elisa-di-rivombrosa-che-fine-hanno-fatto-gli-attori-oggi.mp4`.

## Chưa có / chờ duyệt

- File nhạc Precious Memories (chủ kênh gửi).
- Bố cục end screen 20 s (phải gửi ảnh duyệt trước khi dựng tập đầy đủ).

## Quy chuẩn v3

Các tập có `"version": 3` trong design.json dùng bảng màu và font ở
[v3.json](v3.json), theo [quy chuẩn 19/12](../docs/quy-chuan-v3/QUY_CHUAN_DUNG_KENH_Y.md).
Font từ Google Fonts [Merriweather](https://github.com/google/fonts/tree/main/ofl/merriweather)
và [Atkinson Hyperlegible](https://github.com/google/fonts/tree/main/ofl/atkinsonhyperlegible),
kèm OFL trong fonts/. Dữ liệu bản đồ [Natural Earth, Admin 0, 1:110m](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_admin_0_countries.geojson)
thuộc phạm vi công cộng. File natural-earth-110m.json giữ vành ngoài từng đa giác
với cờ đánh dấu Ý và tọa độ kinh độ, vĩ độ làm tròn đến 0,01°.

Hai mặt nạ đất liền `italy-land.png` và `world-land.png` của bản Vacanze v2
được vẽ từ [Natural Earth 1:50m Land](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_50m_land.geojson)
(phạm vi công cộng), không có đường biên giới. Độ đục phần đất là 217/255.
