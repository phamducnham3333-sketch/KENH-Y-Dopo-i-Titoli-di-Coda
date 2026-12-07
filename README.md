# KÊNH Ý – Dopo i Titoli di Coda (repo KENH-Y-Dopo-i-Titoli-di-Coda)

Xưởng dựng video cho kênh YouTube tiếng Ý **«Dopo i Titoli di Coda»** (diễn viên phim truyền hình Ý cũ giờ ra sao).
Python + Pillow + NumPy + FFmpeg. Không dùng Three.js.

**Đọc `AGENTS.md` trước khi làm bất cứ gì**: luật kênh đã được chủ kênh duyệt.

## Cài đặt

```bash
pip install -r requirements.txt   # cần thêm ffmpeg/ffprobe trên máy
python -m pytest -q tests
```

## Thư mục

```
brand/            brand.json (số liệu nhận diện), README.md, fonts/, sfx/
engine/           dựng video: brand, canvas (nền, chuyển động), text (đánh máy, trồi chữ), layouts, sfx, render
scripts/          import_xlsx, contact_sheet, cut_points, preflight, qa_check
episodes/<tập>/   source.json (từ bảng phân cảnh), storyboard.json; assets/ và audio_local/ không commit
tests/            mỗi test là một luật kênh
```

## Dựng nhanh

```bash
python scripts/import_xlsx.py bang-phan-canh.xlsx episodes/<tập>/source.json
python scripts/preflight.py episodes/<tập>/storyboard.json
python -m engine.render episodes/<tập>/storyboard.json --out out/<ten-file>.mp4 [--start 0 --end 20] [--stills out/stills]
python scripts/qa_check.py out/<ten-file>.mp4 --storyboard episodes/<tập>/storyboard.json
```

Tập mẫu: `episodes/elisa-di-rivombrosa/` (1 phút đầu, bản chủ kênh duyệt v11).
