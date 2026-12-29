---
name: heritage-infovis-mg-kit
description: 非遗/老字号/传统文化信息可视化海报转 MG 动态长卷的全流程工具包：分层 PSD 干净提取、Illustrator 图像描摹 AI/SVG 矢量、AE 脚本化多章节动画、主题配乐/配音/拟音混音、成片编码与项目交付打包；并覆盖信息可视化课程作业提交链路（源文件+3 张展板+1 个动画信息可视化视频+1 张 A3 综合电子版、Photoshop 原生分层综合展板与顶栏学生信息、6 张动画截图面板、去除版本/定稿信息、二维码植入展板、QQ 闪传扫码卡片与二维码验证、学习通提交包整理）。适用于用户要求「把信息可视化海报/展板转成 AE 动态视频」「已验收展板做 60–90s 展陈镜头动画（推拉摇移 + 逐元素入场 + 画面内字幕；含 90s 分镜式 V2：章节卡→排头镜→每镜一模块特写 + fadeOutAt 退场；含 90s 大元素 V3：无预合成、CAM 逐帧预生成、plan_fades 自动退场、屏幕巨字 WMS）」「从 PSD 提取矢量元件」「用 AI 矢量优化 AE 动画」「给 AE 成片配乐配音/纯配乐」「在 .aep 主合成里内建配乐/音效分轨并快速换配乐风格不重渲画面」「修圆环进度点均布、五瓣风味轮、七步横向节点带等环图排布」「整理成可发布交付包」「做课程作业 A3 综合电子版/综合展板」「加二维码/扫码观看/QQ 闪传卡片」「去掉版本号/定稿信息」「整理学习通提交包」，或需要复用《酱园春秋》四季长卷（含 v6.3 环图修订 / v6.4 配乐换风格）、《凤冠霞帔》81s v1 / 90s V2 / 90s V3 展板动画及 2026-12 课程提交包工作流时。
---

# 非遗信息可视化海报 → AI 矢量 → AE 动态长卷

## 适用场景
- 非遗、老字号、节令/四季、地域文化主题的信息可视化海报要做动态长卷、MG 动画或展映视频。
- 已有 A3/300dpi 分层 PSD 与终稿 PNG，需要提取干净图层并转为 AI/SVG 矢量。
- 已有**验收定稿的分层展板**（PSD/PNG + 文字清单），要做 60–90 s 展陈动画（不推翻版式，只做镜头 + 入场 + 字幕 + 配乐）——走路线 C。
- 需要用 After Effects 原生文字层与脚本化关键帧搭建 1920×1080 / 25fps 多章节动画。
- 需要给成片做配音、主题配乐、拟音音效，或出多风格配乐备选并归档版本。
- 需要整理成可发布、可交接的项目文件夹与说明文档。
- **信息可视化课程作业提交**：课程要求「源文件 + 3 张展板 + 1 个动画视频 + 1 张综合电子版」；需要 Photoshop 原生分层 A3 综合展板（顶栏学生信息、右下多张动画截图、内嵌二维码）、清理版本/定稿字样、生成 QQ 闪传/云盘扫码卡片并整理学习通提交包。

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
- 把混音/分轨加入 AE：复制 `scripts/aep_add_audio.jsx`，改顶部 `CFG` 路径，用 `AfterFX.exe -noui -r` 运行；原 AEP 不动、另存新 AEP、每条音轨单独一层。若工程本身由 `build_*.py` 重建，也可在主合成段末尾直接 `layers.add(imp(...))` 两条（配乐纯轨＋音效轨），新音频须先拷进 `assets/`；核对层表用 `scripts/aep_check_layers.jsx`。
- 交付目录、文档要求与验收清单见 [references/delivery.md](references/delivery.md)。

### 6. 环图排布与配乐换风格（v6.3–v6.4 沉淀）
- **做环形/花轮/步骤节点前先读 [references/ring-layout-and-audio-swap.md](references/ring-layout-and-audio-swap.md)**：进度点按 `360/n` 等角均布（首点对第一扇区中心）；分类轮做成「匾额题签＋瓣内文字＋中宫圆章＋外环放射线」；6–7 步不挤环弧，改底部横向节点带（圆章小图＋朱砂序号章＋下方名称），圆环等比缩小只框主插画。
- 需要换配乐风格又不动画面：新曲先 `loudnorm` 再与旧 SFX 轨混音（例 `bgm×0.80 + sfx×0.80`、峰归一到 0.88，母带 ≈ −14.9 LUFS / TP −1.1），AEP 里配乐、音效各占独立音频层；成片直接流拷贝旧画面 MP4 + 新混音 `-c:v copy -c:a aac -b:a 256k` 重封装，`ffprobe` 核对帧数/时长。

### 7. 课程提交包：A3 综合电子版 + 学习通 + 扫码二维码
- 做「综合电子版/综合展板 / 学习通提交 / 学习通四项交付 / 二维码放进展板 / 去版本信息 / QQ 闪传扫码观看」时，**先读 [references/course-submission-a3-qr.md](references/course-submission-a3-qr.md)**（含实测版式坐标、PS 原生文字层流程、去版本字样清单、二维码避让与解码验收、提交目录）。
- 四条硬规则：① 综合展板必须 PS 原生文字层 + 独立图片图层（PIL 只做无字装饰基底）；② 顶部学生信息放 `STUDENT` 配置，用户给值后重跑；③ 版本信息分散在展板 PIL 脚本、PSD 文字层、specs JSON、A3 脚本四处，必须一起清并重出（含展板 JPG + PSD + 提交副本）；④ 二维码放右下动画截图面板右下角、白底金框 + 小字「扫码观看」，朱印「物」避让到面板右上角，最终从母版 JPG 裁剪解码验证。
- 扫码平台：**B 站普通稿件只有「公开可见/仅自己可见」，没有「仅链接可见」**；要求只扫码看时改「仅自己可见」并换 QQ 闪传/云盘未公开链接（QQ 闪传浏览器实测可直接在线播放，链接 180 天过期）。二维码/卡片用 `scripts/make_qr_card.py` 生成，纯码/卡片/最终展板三处都要 `cv2` 解码通过。
- 模板：`scripts/make_submission_a3_ps_template.py` 是《凤冠霞帔》A3 合成脚本的通用模板（复制后改 `ROOT / STUDENT / BOARDS / SHOTS / QR_PATH`）；`scripts/make_qr_card.py` 可定制标题/副题/平台 tag/有效期小字。

## 工具脚本速查
| 脚本 | 作用 | 依赖 |
| --- | --- | --- |
| `scripts/psd_layer_export.py` | 列 PSD 图层 / 导出指定层透明 PNG | psd-tools、Pillow |
| `scripts/trace_illustrator.py` | Illustrator 描摹，输出无位图 AI+SVG | Windows、pywin32、Illustrator |
| `scripts/synth_foley.py` | 合成 17 个东方主题 WAV 音效 | numpy |
| `scripts/mix_soundtrack.py` | BGM+音效（+配音闪避）混音与分轨 | numpy |
| `scripts/aep_add_audio.jsx` | 向 AE 主合成添加独立音频层并另存副本 | AE 2023 |
| `scripts/aep_check_layers.jsx` | 读取 AEP 主合成全部图层（hasAudio/audioActive/enabled/入出点）写日志，不改工程 | AE 2023 |
| `scripts/verify_delivery.py` | 校验成片规格、编码与响度 | ffmpeg、ffprobe |
| `scripts/tif2jpg.py` | AE 抽帧 TIFF 目录 → JPG 预览（RGBA 衬底、按宽缩放） | Pillow |
| `scripts/mp4_keyframes.py` | 成片按时间点抽关键帧 `KF##_t.jpg`（交付包「关键帧预览」/ 编码后复核） | ffmpeg |
| `scripts/make_qr_card.py` | 生成 1200×1200 纯二维码 + 900×1200 @300dpi 宣纸金框卡片并 cv2 解码自检 | qrcode、Pillow、opencv-python |
| `scripts/make_submission_a3_ps_template.py` | A3 综合展板（3 展板 + 6 截图 + 顶栏学生信息 + 二维码）PS 原生合成模板 | Photoshop 24.2、pywin32、Pillow |

## 快速排错
- 花轮/含字复杂元件：PSD 干净轮盘+原生文字层重排若字太小，回退到用户认可的终稿区域描摹，记录来源，别反复覆盖。
- 用户已改 AEP 后要求配乐：不要重跑旧 `build_*.py`/`package_*.py`，它们可能用旧素材覆盖用户 AEP；复制用户 AEP 后只追加音轨或复用帧序列。
- 用户说「很喜庆，适合新年」的 BGM：单独归档为 `新年喜庆备用版_适合新年`（成片+配乐+总混音+AEP 备份+说明），再生成符合品牌的新配乐替换主版。
- 多风格试听后用户选定：把选定版复制为 `05_纯配乐版` 主文件，原主版归档进 `06_配乐风格备选/D_原主版...`，同步更新 AE 音轨层名与说明，不删任何备选。
- 动画里出现「没到时间就淡淡显影」：`animIn` 少了 t0 的 `opacity=0` 与 pos/scale 基准 key（详见 board-to-ae-motion.md §4）。
- 画面文字显示字面 `\r` 或整片文字挤左上角：`\r` 未转成 JS 转义；文字中心坐标应 `bbox/4`（不是 /8）。
- 章节栏左侧被裁 / 字幕长行溢出底板：先 PIL 实测字宽；CHX 改 296、EN 缩到 17px/trk200，字幕超宽拆两行换 `ui_plate2`。
- 卡片上沿压住字幕底板：把该镜 `cy` 往下调 15–20（`cy ≤ y_bot − (931−540)/s`），改后需全量重建（~4 min）再复核那一帧。
- 用户嫌成片「画面密集 / 显示效果差 / 注意节奏」：走 board-to-ae-motion.md **§10 V2 分镜式改版**（全分辨率分层 + 章节卡 + 排头镜 + 每镜一模块 0.77–1.97× + 一镜一条 36 px 字幕 + 顶栏纸带 + 90 s 分幕）。
- 用户说「小红点还是不平均」：别按各扇区起点放，改 `360/n` 等角均布并把首点对第一扇区中心（春 7 点：−67.4° 起每 51.43°）。
- 用户嫌圆盘/风味轮「很丑、很散」：按 references/ring-layout-and-audio-swap.md §2.2 重做成匾额题签＋五瓣花轮（字嵌瓣内）＋中宫圆章＋细外环与放射线。
- 用户嫌环上 7 个节点「不和谐、很丑」：环只框主插画并整体缩到 0.855，节点移到底部横向步骤带（y=958、x0=135、步距 121，圆章 d80，序号章 d24，名称 y+68）；旧图发虚就重绘，别硬用。
- 圆盘要「一直转」：旋转组件给 LINEAR Rotate Z 关键帧覆盖整段（别只做入场缓动）；轮内文字要从 PSD 原生文本层合成带字轮图，别手打文案。
- 用户嫌 V2「节奏还是有问题 / 内容还得改 / 要震撼大元素动画」：走 **§11 V3 大元素版**——取消整板预合成，CAM1/2/3 逐帧预生成（s 0.68–2.4×、可旋转荡镜），plan_fades 全镜扫掠自动退场 + ghost_report 门禁，屏幕巨字 WMS，六礼整环/三书带/点翠推镜/珍珠阵/五朝逐袍/团花/基因双环等 70+ 大元素层；取景可用屏域仅 y 135–925（双行字幕板顶 930），整环/整列须反推 s 与 cy。
- 特写镜边缘露出半截相邻模块 / 空白纸 flap / 上一面板残字：给上一镜模块加 `fadeOutAt(L,t0,dur)` 在转场前淡出（§10.2），或把擦入提前到与镜头落地同步。
- 顶栏纸带下透出板内小字鬼影：实心区加深（Y_SOLID 84 / fade 到 122 / 铜线 y94，画布 1920×128，AE 位 [960,64]）。
- 成片 ebur128 真峰值超线（AAC 溢出 0.4–1.1 dB）：编码时 `-af volume=-0.6dB` 提前压；`alimiter level=disabled` 是错写法会抬峰；不要对已重编码音轨反复 loudnorm。
- 用户说「这个版本信息删掉，我要上传作业」：不要只改 A3 文字；同时 grep `展陈定稿|V5|V3.2|2026.12|版本`，改 `v5.py` 重出展板 JPG、改 PSD 文字层（按改前右边界平移保持右对齐）、改 specs JSON、改 A3 脚本（右上/页脚/动画面板版本行），再重跑 `ps`；核对 4 个位置 + 更新文档里的文字层数量。
- 用户问「B 站能限制只扫码观看吗」：不能。B 站仅公开/仅自己可见，仅自己可见不能分享扫码；改「仅自己可见」并删旧码，换 QQ 闪传等未公开链接，重出二维码和卡片；从最终展板母版裁剪解码验证。
- 综合展板加二维码后报 `nm is not defined` / 置入图层名错：`run_ps()` 的 placements 要补 `elif kind == 'qr'`；二维码压住朱印或正文：先核 `seal_paper` 坐标（把「物」印移到面板右上角）与 `QR_X/QR_Y/QR_SIZE`，保证不压正文、底注、朱印。
- 展板分层 PSD 改字后忘记同步提交包：修改 `04_...\分层PSD\成品` 后必须复制到 `05_提交_学习通\01_源文件\展板分层PSD\`，并同步更新 `提交清单.md` 与 `00_项目总览.md` 的文字层数量。