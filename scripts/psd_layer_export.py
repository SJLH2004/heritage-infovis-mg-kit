# -*- coding: utf-8 -*-
"""列出分层 PSD 的图层并导出指定图层的干净透明 PNG。

用法：
  python psd_layer_export.py input.psd --list [--kind pixel,type] [--limit 80]
  python psd_layer_export.py input.psd --export 32,40,66 --out-dir out/layers
  python psd_layer_export.py input.psd --export-name "工人,陶缸" --out-dir out/layers

依赖：psd-tools、Pillow。输出文件名为 `序号_图层名.png`，保留原图像素尺寸（画布大小）。
注意：这是读取 PSD 原生图层，不是截图；文字层可用 --kind type 审阅，但动画中优先用 AE 原生文字层重排。
"""
import argparse
import re
from pathlib import Path

from PIL import Image
from psd_tools import PSDImage


def safe_name(s: str) -> str:
    s = re.sub(r"[\\/:*?\"<>|\r\n\t]+", "_", s).strip(" ._")
    return (s or "layer")[:48]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("input_psd")
    ap.add_argument("--list", action="store_true", help="列出全部图层")
    ap.add_argument("--kind", default="", help="逗号分隔的图层类型，如 pixel,type,shape,smartobject,group")
    ap.add_argument("--limit", type=int, default=0, help="列表最多显示条数（0=全部）")
    ap.add_argument("--export", default="", help="要导出的图层序号（逗号分隔，与 --list 编号一致）")
    ap.add_argument("--export-name", default="", help="要导出的图层名称关键词（逗号分隔，命中即导出）")
    ap.add_argument("--out-dir", default="psd_layers", help="导出目录")
    ap.add_argument("--preview-bg", action="store_true", help="额外在米白底上合成预览 jpg")
    args = ap.parse_args()

    psd = PSDImage.open(args.input_psd)
    layers = list(psd.descendants())
    kinds = {k.strip() for k in args.kind.split(",") if k.strip()}

    if args.list or (not args.export and not args.export_name):
        shown = 0
        print(f"PSD {psd.width}x{psd.height} layers={len(layers)}")
        for i, layer in enumerate(layers):
            if kinds and layer.kind not in kinds:
                continue
            text = ""
            if layer.kind == "type":
                try:
                    text = " | text=" + repr((layer.text or "").replace("\n", " / ")[:80])
                except Exception:
                    text = ""
            print(f"{i:03d} {layer.kind:<11} vis={int(layer.visible)} bbox={layer.bbox} name={layer.name!r}{text}")
            shown += 1
            if args.limit and shown >= args.limit:
                print(f"... (limit {args.limit})")
                break

    if args.export or args.export_name:
        out = Path(args.out_dir)
        out.mkdir(parents=True, exist_ok=True)
        targets = []
        if args.export:
            targets += [int(x) for x in args.export.split(",") if x.strip()]
        keys = [k.strip() for k in args.export_name.split(",") if k.strip()]
        if keys:
            for i, layer in enumerate(layers):
                if i not in targets and any(k in layer.name for k in keys):
                    targets.append(i)
        for i in sorted(set(targets)):
            if i < 0 or i >= len(layers):
                print("skip invalid index", i)
                continue
            layer = layers[i]
            img = layer.topil()
            if img is None or img.size[0] == 0 or img.size[1] == 0:
                print("skip empty/group layer", i, layer.name)
                continue
            png = out / f"{i:03d}_{safe_name(layer.name)}.png"
            img.convert("RGBA").save(png)
            print("exported", png, img.size)
            if args.preview_bg:
                bg = Image.new("RGBA", img.size, (244, 238, 224, 255))
                bg.alpha_composite(img.convert("RGBA"))
                bg.convert("RGB").save(png.with_suffix(".jpg"), quality=92)


if __name__ == "__main__":
    main()