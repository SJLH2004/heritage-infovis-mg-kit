# -*- coding: utf-8 -*-
"""从成片 MP4 按时间抽关键帧（交付包「关键帧预览」/ 编码后复核）。

用法:
    python mp4_keyframes.py <video.mp4> <out_dir> t1 t2 ...
    python mp4_keyframes.py in.mp4 out_dir 1.2 4.2 9.2 12.8 ...
    python mp4_keyframes.py in.mp4 out_dir --from-timeline spec.txt   # 每行 "t,label" 或纯 t
- 需要系统可用的 ffmpeg（默认 ffmpeg，或 --ffmpeg C:/ffmpeg/bin/ffmpeg.exe）。
- 输出: KF01_001.2s.jpg（按时间升序），2 px 宽量化保真。
"""
import os
import subprocess
import sys


def find_ffmpeg(argv):
    for i, a in enumerate(argv):
        if a == "--ffmpeg" and i + 1 < len(argv):
            return argv[i + 1]
    return "ffmpeg"


def main():
    argv = sys.argv[:]
    ffmpeg = find_ffmpeg(argv)
    if "--ffmpeg" in argv:
        k = argv.index("--ffmpeg")
        argv = argv[:k] + argv[k + 2:]
    if len(argv) < 4:
        print(__doc__)
        sys.exit(1)
    mp4, out = argv[1], argv[2]
    times = []
    if argv[3] == "--from-timeline":
        for line in open(argv[4], encoding="utf-8"):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            times.append(float(line.split(",")[0]))
    else:
        times = [float(x) for x in argv[3:]]
    times.sort()
    os.makedirs(out, exist_ok=True)
    for i, t in enumerate(times, 1):
        dst = os.path.join(out, "KF%02d_%05.1fs.jpg" % (i, t))
        r = subprocess.run([ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                            "-ss", "%.3f" % t, "-i", mp4, "-frames:v", "1", "-q:v", "2", dst])
        if r.returncode != 0:
            print("fail", t)
    print("ok", len(times), "->", out)


if __name__ == "__main__":
    main()