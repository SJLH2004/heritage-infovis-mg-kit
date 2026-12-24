---
name: heritage-infovis-mg-kit
description: 非遗/老字号/传统文化信息可视化海报转 MG 动态长卷的全流程工具包：分层 PSD 干净提取、Illustrator 图像描摹 AI/SVG 矢量、AE 脚本化多章节动画、主题配乐/配音/拟音混音、成片编码与项目交付打包。适用于用户要求「把信息可视化海报/展板转成 AE 动态视频」「已验收展板做 60–90s 展陈镜头动画（推拉摇移 + 逐元素入场 + 画面内字幕）」「从 PSD 提取矢量元件」「用 AI 矢量优化 AE 动画」「给 AE 成片配乐配音/纯配乐」「整理成可发布交付包」，或需要复用《酱园春秋》四季长卷、《凤冠霞帔》81s 展板动画工作流时。
---

# 非遗信息可视化海报 → AI 矢量 → AE 动态长卷

## 适用场景
- 非遗、老字号、节令/四季、地域文化主题的信息可视化海报要做动态长卷、MG 动画或展映视频。
- 已有 A3/300dpi 分层 PSD 与终稿 PNG，需要提取干净图层并转为 AI/SVG 矢量。
- 已有**验收定稿的分层展板**（PSD/PNG + 文字清单），要做 60–90 s 展陈动画（不推翻版式，只做镜头 + 入场 + 字幕 + 配乐）——走路线 C。
- 需要用 After Effects 原生文字层与脚本化关键帧搭建 1920×1080 / 25fps 多章节动画。
- 需要给成片做配音、主题配乐、拟音音效，或出多风格配乐备选并归档版本。
- 需要整理成可发布、可交接的项目文件夹与说明文档。

## 不可妥协的规则
1. **不用截图代替 PSD 提取**：有 PSD 先用 `psd_layer_export.py` 读取原生图层；只有用户明确认可或 PSD 重建效果明显更差时，才用终稿区域裁切描摹，并在清单中标注来源。
2. **不覆盖用户原件**：原 PSD、终稿海报、用户修改过的 AEP 一律不动；任何重混音/重渲染先在副本上做，新 AEP 另存命名版本。
3. **视觉基调**：宣纸米白/墨褐/朱砂红、宋体/衬线、非遗档案与版画气质；拒绝 3D 渲染、写实照片、卡通、过度渐变。新项目继承用户自己的色板与字体规范。
4. **可编辑交付**：海报 PSD 保留可编辑文字层；AI 元件只留矢量无参考位图；AE 中标题与数据用原生文字层。
5. **如实标注**：素材来源、BGM 生成方式、配音稿与时间码、混音参数、未覆盖声明都写进交付说明。

## 标准流程

### 0. 资产与目标确认
- 清点 PSD/PNG/AI/SVG/AEP，确定视频规格：默认 1920×1080、25fps、42.0s（1050 帧）；展板镜头型 60–90 s（如《凤冠霞帔》81.0 s / 2025 帧）；长卷按章节划分时间窗。
- 先看现有交付目录（`01_AI矢量元件` … `06_配乐风格备选`）避免重复造文件；读取已有脚本与 AEP 结构记录，再决定新建或增量。
- 展板阶段的体量/配色共识（暗绛重彩+宣纸题跋、有效内容 65–75%、单一主视觉锚点 30–45%、五层分离便于拆动画）与原版方向系列优化规则，见 `poster-hybrid-kit` 的 `references/design-grammar.md` 第九、十节。

### 1. PSD 分层提取 → AI 矢量
- 列层：`python scripts/psd_layer_export.py poster.psd --list --limit 120`；用 `--kind type` 审阅文字层文案。
- 导出干净层：`python scripts/psd_layer_export.py poster.psd --export 32,40 --out-dir out/psd_layers --preview-bg`。
- 描摹：`python scripts/trace_illustrator.py in.png out.ai --svg out.svg --preset 11`（彩色人物/插画，16 色）或 `--preset 17`（纯几何线稿）。脚本会删掉参考位图，只留矢量路径。
- 细节与花轮等复杂元件取舍见 [references/psd-to-ai.md](references/psd-to-ai.md)。

### 2. AE 搭建与渲染
- 先选路线：
  - **路线 A（AI 矢量元件）**：主合成 1920×1080 / 25fps；章节预合成叠放；AI 带米白底时对该层设 `BlendingMode.DARKEN`；所有文字用原生文字层。
  - **路线 C（已验收分层展板 → 逐元素镜头动画，60–90 s）**：板面合成 1754×2480（= A3 3508×4960 ÷2），每元素独立 PNG/原生文字层；三参数摄影机 `(t, s, cx, cy, ease)` + `animIn` 入场 + 字幕板/章节栏 + 画面内字幕。**做这类任务先读 [references/board-to-ae-motion.md](references/board-to-ae-motion.md)**（含防压字幕公式、幽灵显影坑、QA 抽帧节奏、整段渲染耗时）。
- 时间结构、关键帧转场、aerender 与抽帧 QA 见 [references/ae-build.md](references/ae-build.md)。
- 硬性三条：① `animIn` 必须在 t0 先钉 `opacity=0` + 初始 pos/scale key（否则未入场元素全程缓慢显影）；② 每推入一个镜头都用「逻辑 y = cy + (y_screen−540)/s」复算最低元素是否压 caption 上沿（931 双行 / 957 单行）；③ 字幕/章节栏文字先 PIL 测宽再定位（超宽拆两行换 ui_plate2；左栏 CHX≥296）。
- 只改声音不改画面时：**复用已验收的帧序列**（如 `frames/f_%04d.tif`），不要重渲染覆盖。
- 用户手动改过 AEP 后（替换轮盘、裁出入点等）：先用 ExtendScript 读取其结构并对关键帧/层数截图或记录，再以副本渲染；原 AEP 保留。
- 渲染节奏：aerender 单帧调用有 ~20 s 启动开销，连续批量才快（实测 2025 帧 / 1920×1080 TIFF 仅 3 分 04 秒）；抽帧 QA 用一次调用渲多帧，别逐帧调。

### 3. 配乐 / 配音 / 拟音
- 主题拟音：`python scripts/synth_foley.py --out sfx_theme`（17 个东方拟音：五声编钟、铜锣、纸卷、朱印、竹梆、陶缸、水滴、倒油、蒸汽、雨、木鼓）。
- BGM：用可用音乐生成工具的 42s 纯器乐 prompt（主题、情绪、乐器、情绪曲线、连续不断、无人声）；生成后检查能量包络，静音/提前收尾就裁切微调或重生成。
- 配音：按段落窗口生成并压限，输出配音稿 `.md`、字幕 `.srt`、时间表 `.json`。
- 混音：`python scripts/mix_soundtrack.py --bgm bgm.wav --cues cues.json --sfx-dir sfx_theme --duration 42 --out mix.wav --stems-dir stems`；带配音加 `--voice` 自动闪避。
- 风格模板、实测增益、响度目标与版本策略见 [references/audio.md](references/audio.md)。

### 4. 编码与验收
```bash
ffmpeg -y -framerate 25 -i frames/f_%04d.tif -i mix.wav \
  -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart out.mp4
python scripts/verify_delivery.py --video out.mp4 --expect-duration 42 --expect-size 1920x1080 --expect-fps 25   # 时长改成实际值
```
- 目标响度约 -15.3 ~ -15.5 LUFS、真峰值 ≤ -1.0 dBFS；编码后复测。
- 交付预览：视频用 `<RichMediaCard>`；说明、分轨 WAV、AEP 用 `present_files`；同一文件不重复展示。

### 5. 声音回嵌 AE 与打包
- 把混音/分轨加入 AE：复制 `scripts/aep_add_audio.jsx`，改顶部 `CFG` 路径，用 `AfterFX.exe -noui -r` 运行；原 AEP 不动、另存新 AEP、每条音轨单独一层。
- 交付目录、文档要求与验收清单见 [references/delivery.md](references/delivery.md)。

## 工具脚本速查
| 脚本 | 作用 | 依赖 |
| --- | --- | --- |
| `scripts/psd_layer_export.py` | 列 PSD 图层 / 导出指定层透明 PNG | psd-tools、Pillow |
| `scripts/trace_illustrator.py` | Illustrator 描摹，输出无位图 AI+SVG | Windows、pywin32、Illustrator |
| `scripts/synth_foley.py` | 合成 17 个东方主题 WAV 音效 | numpy |
| `scripts/mix_soundtrack.py` | BGM+音效（+配音闪避）混音与分轨 | numpy |
| `scripts/aep_add_audio.jsx` | 向 AE 主合成添加独立音频层并另存副本 | AE 2023 |
| `scripts/verify_delivery.py` | 校验成片规格、编码与响度 | ffmpeg、ffprobe |
| `scripts/tif2jpg.py` | AE 抽帧 TIFF 目录 → JPG 预览（RGBA 衬底、按宽缩放） | Pillow |
| `scripts/mp4_keyframes.py` | 成片按时间点抽关键帧 `KF##_t.jpg`（交付包「关键帧预览」/ 编码后复核） | ffmpeg |

## 快速排错
- 花轮/含字复杂元件：PSD 干净轮盘+原生文字层重排若字太小，回退到用户认可的终稿区域描摹，记录来源，别反复覆盖。
- 用户已改 AEP 后要求配乐：不要重跑旧 `build_*.py`/`package_*.py`，它们可能用旧素材覆盖用户 AEP；复制用户 AEP 后只追加音轨或复用帧序列。
- 用户说「很喜庆，适合新年」的 BGM：单独归档为 `新年喜庆备用版_适合新年`（成片+配乐+总混音+AEP 备份+说明），再生成符合品牌的新配乐替换主版。
- 多风格试听后用户选定：把选定版复制为 `05_纯配乐版` 主文件，原主版归档进 `06_配乐风格备选/D_原主版...`，同步更新 AE 音轨层名与说明，不删任何备选。
- 动画里出现「没到时间就淡淡显影」：`animIn` 少了 t0 的 `opacity=0` 与 pos/scale 基准 key（详见 board-to-ae-motion.md §4）。
- 画面文字显示字面 `\r` 或整片文字挤左上角：`\r` 未转成 JS 转义；文字中心坐标应 `bbox/4`（不是 /8）。
- 章节栏左侧被裁 / 字幕长行溢出底板：先 PIL 实测字宽；CHX 改 296、EN 缩到 17px/trk200，字幕超宽拆两行换 `ui_plate2`。
- 卡片上沿压住字幕底板：把该镜 `cy` 往下调 15–20（`cy ≤ y_bot − (931−540)/s`），改后需全量重建（~4 min）再复核那一帧。