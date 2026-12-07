"""Dò khoảng lặng trong audio giọng đọc để chọn mốc cắt cảnh.

    python scripts/cut_points.py episodes/<tập>/audio_local/voice.mp3 [--to 90] [--db -40] [--min 0.12]

In các đoạn có tiếng (bắt đầu–kết thúc, giây). Mốc cắt cảnh đặt trong khoảng lặng giữa hai câu, không cắt giữa câu.
Đoạn nói rất ngắn trùng chỗ bảng phân cảnh ghi «grazie», «ciao»… là dấu hiệu tiếng thừa của ElevenLabs: báo chủ kênh nghe lại.
"""
import argparse
import re
import subprocess


def speech_segments(path, to=None, db=-40, min_sil=0.12):
    cmd = ["ffmpeg", "-v", "info"] + (["-t", str(to)] if to else []) + ["-i", path, "-af",
                                                                       f"silencedetect=n={db}dB:d={min_sil}", "-f", "null", "-"]
    err = subprocess.run(cmd, capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    dur = to or 0.0
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err)
    if m:
        h, mi, s = m.groups()
        dur = min(to or 1e9, int(h) * 3600 + int(mi) * 60 + float(s))
    segs, cur = [], 0.0
    for s, e in zip(starts, ends + [dur] * (len(starts) - len(ends))):
        if s - cur > 0.05:
            segs.append((round(cur, 2), round(s, 2)))
        cur = e
    if dur - cur > 0.05:
        segs.append((round(cur, 2), round(dur, 2)))
    return segs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--to", type=float)
    ap.add_argument("--db", type=float, default=-40)
    ap.add_argument("--min", type=float, default=0.12)
    a = ap.parse_args()
    for s, e in speech_segments(a.audio, a.to, a.db, a.min):
        flag = "  ← ngắn, kiểm tra tiếng thừa" if e - s < 1.2 else ""
        print(f"{s:8.2f} – {e:8.2f}  ({e - s:4.2f}s){flag}")


if __name__ == "__main__":
    main()
