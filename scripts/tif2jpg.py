# -*- coding: utf-8 -*-
"""TIFF 抽帧目录 → JPG 预览目录（供 AE QA 目视检查）。

用法:
    python tif2jpg.py <src_tif_dir> <dst_jpg_dir> [width=1280] [bg=20,20,20]

- 读 src 下全部 *.tif/*.tiff；RGBA 以 bg 色衬底后展平；等比例缩到 width 宽；存同名 .jpg (q=88)。
"""
import glob
import os
import sys

from PIL import Image


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    src, dst = sys.argv[1], sys.argv[2]
    width = int(sys.argv[3]) if len(sys.argv) > 3 else 1280
    bgc = tuple(int(x) for x in (sys.argv[4] if len(sys.argv) > 4 else "20,20,20").split(","))[:3]
    os.makedirs(dst, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, "*.tif")) + glob.glob(os.path.join(src, "*.tiff")))
    if not files:
        print("no tif in", src)
        sys.exit(2)
    n = 0
    for p in files:
        im = Image.open(p)
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA")
            bg = Image.new("RGB", im.size, bgc)
            bg.paste(im, mask=im.split()[3])
            im = bg
        im = im.convert("RGB")
        w, h = im.size
        if width and w != width:
            im = im.resize((width, int(round(h * width / w))), Image.LANCZOS)
        im.save(os.path.join(dst, os.path.splitext(os.path.basename(p))[0] + ".jpg"), quality=88)
        n += 1
    print("ok", n)


if __name__ == "__main__":
    main()