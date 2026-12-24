# -*- coding: utf-8 -*-
"""用 Adobe Illustrator 的「图像描摹」把素材图转为可编辑 AI + SVG（仅 Windows + pywin32）。

用法：
  python trace_illustrator.py input.png output.ai --svg output.svg --preset 11
  python trace_illustrator.py input.png output.ai --preset 17    # 几何线稿/技术绘图

预设参考（Illustrator 中文版 tracingPresetsList 索引）：
  11 = 16 色（适合版画/人物/彩色插画）
  17 = 技术绘图（适合纯几何线稿，不适合人物）
脚本只保留展开后的矢量路径层，不把参考位图写进最终 AI/SVG。
"""
import argparse
import json
import tempfile
import time
from pathlib import Path

from PIL import Image


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("input_image")
    ap.add_argument("output_ai")
    ap.add_argument("--svg", default=None)
    ap.add_argument("--preset", type=int, default=11)
    args = ap.parse_args()

    try:
        import win32com.client
    except ImportError as e:
        raise SystemExit("需要 Windows 与 pywin32：pip install pywin32") from e

    img = Path(args.input_image).resolve()
    ai_path = Path(args.output_ai).resolve()
    svg_path = Path(args.svg).resolve() if args.svg else ai_path.with_suffix(".svg")
    ai_path.parent.mkdir(parents=True, exist_ok=True)
    for p in (ai_path, svg_path):
        if p.exists():
            p.unlink()

    w, h = Image.open(img).size
    log_path = Path(tempfile.gettempdir()) / f"ai_trace_{int(time.time())}.log"
    log_path.write_text("", encoding="utf-8")

    def fwd(p: Path) -> str:
        return json.dumps(str(p).replace("\\", "/"))

    js = f"""
var LOG = {fwd(log_path)};
function log(s) {{ var f=new File(LOG); f.open('a'); f.encoding='UTF8'; f.writeln(String(s)); f.close(); }}
try {{
  app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
  var doc = app.documents.add(DocumentColorSpace.RGB, {w}, {h});
  while (doc.layers.length > 1) doc.layers[doc.layers.length-1].remove();
  var traceLayer = doc.layers[0]; traceLayer.name = 'AI矢量_描摹';
  var raster = traceLayer.placedItems.add();
  raster.file = File({fwd(img)});
  raster.position = [0, {h}]; raster.width = {w}; raster.height = {h};
  var t = raster.trace();
  var presetName = app.tracingPresetsList[{args.preset}];
  log('preset=' + presetName);
  t.tracing.tracingOptions.loadFromPreset(presetName);
  app.redraw();
  t.tracing.expandTracing();
  log('expanded; placedItems=' + doc.placedItems.length + ' rasterItems=' + doc.rasterItems.length);
  // 清理任何残留位图，只留矢量
  while (doc.rasterItems.length > 0) doc.rasterItems[0].remove();
  while (doc.placedItems.length > 0) doc.placedItems[0].remove();
  var aiOpts = new IllustratorSaveOptions();
  doc.saveAs(File({fwd(ai_path)}), aiOpts);
  log('ai saved');
  var svgOpts = new ExportOptionsSVG();
  svgOpts.embedRasterImages = false;
  doc.exportFile(File({fwd(svg_path)}), ExportType.SVG, svgOpts);
  log('svg saved');
  doc.close(SaveOptions.DONOTSAVECHANGES);
  'OK';
}} catch(e) {{
  log('ERROR ' + e + ' line=' + (e.line || '?'));
  try {{ app.activeDocument.close(SaveOptions.DONOTSAVECHANGES); }} catch(e2) {{}}
  throw e;
}}
"""
    app = win32com.client.Dispatch("Illustrator.Application")
    time.sleep(1)
    print(app.DoJavaScript(js))
    print(log_path.read_text(encoding="utf-8", errors="replace"))
    print(ai_path, ai_path.stat().st_size if ai_path.exists() else 0)
    print(svg_path, svg_path.stat().st_size if svg_path.exists() else 0)


if __name__ == "__main__":
    main()