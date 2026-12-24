# 阶段一：PSD 分层提取与 AI 矢量描摹

## 1. 资产盘点
- 收集：终稿 PNG（视觉基准）、分层 PSD（唯一合法素材源）、用户认可过的 AI/SVG、AEP。
- 先列出每张海报：主题季节、核心图形、数据文案、色板、画布尺寸、PSD 图层总数。
- 锁定「可动元件」清单：主结构、人物、器物、图标、花轮/工艺环、数据条、章节字、印章。

## 2. 从 PSD 提取干净图层（禁止用截图代替）
```bash
python scripts/psd_layer_export.py poster_春.psd --list --limit 120
python scripts/psd_layer_export.py poster_春.psd --list --kind type
python scripts/psd_layer_export.py poster_春.psd --export 32,40,66 --out-dir out/psd_layers --preview-bg
```
原则：
- **先 PSD 原生层**：优先选无字、无相邻元素、带透明通道的 pixel/shape 层；文字层用 `--kind type` 审阅文案，动画里用 AE 原生文字层重新排版，不把 PSD 文字压成位图。
- **尺寸**：按 PSD 图层原始画布导出，不要缩略图；记录导出来源：PSD 文件名、图层序号、图层名、bbox。
- **合成检查**：导出后在米白宣纸底上预览，确认没有多余底色、杂边、相邻元素残片。
- **花轮/工艺环类文字密集元件**：可先尝试「干净轮盘层 + PSD 原生文字层重排 + 朱印红像素提取」；若重建版文字明显偏小、视觉弱于终稿，**回退到终稿该区域的高分辨率裁切描摹，并在交付清单注明「终稿裁切描摹，非 PSD 原生层」**。不要反复用低质量 PSD 合成版覆盖用户认可的版本。
- **保留备份**：替换任何 AI 前备份旧文件（如 `chun_wheel_pngcrop_backup.ai`），避免丢失可用版本。

## 3. 位图 → AI 矢量（Illustrator）
```bash
python scripts/trace_illustrator.py in/干净层.png out/元件.ai --svg out/元件.svg --preset 11
python scripts/trace_illustrator.py in/几何线稿.png out/几何.ai --preset 17
```
选预设：
- `--preset 11`：16 色，适合版画/人物/彩色插画/器物；保留色块，适合做 MG 元件。
- `--preset 17`：技术绘图，只适合纯几何线稿；用于彩色插画会丢色。
- 描摹完成展开后，脚本自动删除参考位图，AI/SVG 中只留矢量；人工抽检 AI 文件是否仍有嵌入位图。
- 大批量：对每张干净层先跑 900px 预览，确认轮廓/颜色再入正片；命名用英文小写下划线（`chun_workers`、`summer_capsules`、`winter_jars`），避免 AE 素材路径乱码。
- 奶白/宣纸底：若 AI 自带米白底或 SVG 背景不透明，在 AE 中对该 AI 合成层设 `BlendingMode.DARKEN`（或导出透明底），否则会盖住宣纸背景。

## 4. 交付的最小元数据
为每个 AI 元件记录：`name`、`source`（PSD 文件+图层序号/终稿裁切）、`ai_path`、`svg_path`、`used_in_scenes`。写进 `01_AI矢量元件/元件清单.md`，这是后续核对与复用的依据。