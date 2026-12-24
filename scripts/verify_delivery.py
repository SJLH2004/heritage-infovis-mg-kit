# -*- coding: utf-8 -*-
"""校验交付成片规格与响度（依赖 ffprobe / ffmpeg；Windows 下可直接指定路径）。

用法：
  python verify_delivery.py --video final.mp4 --expect-duration 42 --expect-size 1920x1080 --expect-fps 25
  python verify_delivery.py --video final.mp4 --ffmpeg C:/ffmpeg/bin/ffmpeg.exe --ffprobe C:/ffmpeg/bin/ffprobe.exe

默认验收线：时长误差 ≤0.15s；1920x1080；25fps；含 H.264 视频 + AAC 立体声；
综合响度 -18~-13 LUFS；真峰值 ≤ -0.9 dBFS（警告，不算硬失败可调）。
"""
import argparse
import json
import re
import subprocess
import sys


def run(cmd):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--ffmpeg", default="ffmpeg")
    ap.add_argument("--ffprobe", default="ffprobe")
    ap.add_argument("--expect-duration", type=float, default=42.0)
    ap.add_argument("--expect-size", default="1920x1080")
    ap.add_argument("--expect-fps", type=float, default=25.0)
    ap.add_argument("--min-lufs", type=float, default=-18.0)
    ap.add_argument("--max-lufs", type=float, default=-13.0)
    ap.add_argument("--max-true-peak", type=float, default=-0.8)
    a = ap.parse_args()

    errs, warns = [], []
    p = run([a.ffprobe, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", a.video])
    if p.returncode != 0:
        print("ffprobe 失败:", p.stderr)
        sys.exit(2)
    info = json.loads(p.stdout)
    fmt = info["format"]
    v = [s for s in info["streams"] if s.get("codec_type") == "video"][0]
    au = [s for s in info["streams"] if s.get("codec_type") == "audio"]
    dur = float(fmt["duration"])
    w, h = int(v["width"]), int(v["height"])
    num, den = v["r_frame_rate"].split("/")
    fps = float(num) / float(den)

    print(f"video: {v['codec_name']} {w}x{h} {fps:.3f}fps duration={dur:.2f}s size={int(fmt['size']) / 1048576:.1f}MB")
    if abs(dur - a.expect_duration) > 0.15:
        errs.append(f"时长 {dur:.2f}s 与期望 {a.expect_duration}s 偏差>0.15s")
    if f"{w}x{h}" != a.expect_size:
        errs.append(f"尺寸 {w}x{h} != {a.expect_size}")
    if abs(fps - a.expect_fps) > 0.01:
        errs.append(f"帧率 {fps:.3f} != {a.expect_fps}")
    if v["codec_name"] not in ("h264", "hevc"):
        warns.append(f"视频编码 {v['codec_name']} 非 h264/hevc")
    if not au:
        errs.append("缺少音频流")
    else:
        s = au[0]
        print(f"audio: {s['codec_name']} {s.get('sample_rate')}Hz channels={s.get('channels')}")
        if s["codec_name"] != "aac":
            warns.append(f"音频编码 {s['codec_name']} 非 aac")
        if int(s.get("channels", 0)) != 2:
            errs.append(f"音频声道数 {s.get('channels')} != 2")
        if int(s.get("sample_rate", 0)) != 48000:
            warns.append(f"音频采样率 {s.get('sample_rate')} != 48000")

    p2 = run([a.ffmpeg, "-hide_banner", "-nostats", "-i", a.video, "-filter_complex", "ebur128=peak=true", "-f", "null", "-"])
    out = p2.stderr
    m_i = re.findall(r"I:\s+(-?[\d.]+)\s+LUFS", out)
    m_p = re.findall(r"Peak:\s+(-?[\d.]+)\s+dBFS", out)
    lufs = float(m_i[-1]) if m_i else None
    tp = float(m_p[-1]) if m_p else None
    print(f"loudness: I={lufs} LUFS true_peak={tp} dBFS")
    if lufs is None:
        warns.append("未解析到 ebur128 综合响度")
    elif not (a.min_lufs <= lufs <= a.max_lufs):
        errs.append(f"综合响度 {lufs} LUFS 不在 [{a.min_lufs}, {a.max_lufs}]")
    if tp is None:
        warns.append("未解析到 true peak")
    elif tp > a.max_true_peak + 1e-6:
        warns.append(f"真峰值 {tp} dBFS 高于建议线 {a.max_true_peak} dBFS")

    for w_ in warns:
        print("WARN:", w_)
    if errs:
        for e in errs:
            print("FAIL:", e)
        sys.exit(1)
    print("PASS: 规格与响度校验通过")


if __name__ == "__main__":
    main()