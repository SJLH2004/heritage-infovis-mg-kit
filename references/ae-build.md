# 阶段二：AE 脚本化 MG 动画与音频回嵌

> 两种片型：**四季长卷型 42 s**（下 §1–§5，AI 矢量元件逐章入场）与 **展板镜头型 60–90 s**（把已验收分层展板原样放进 AE，做摄影机推拉 + 逐元素入场 + 画面内字幕 → 见 [board-to-ae-motion.md](board-to-ae-motion.md)，《凤冠霞帔》81 s 实例：CAM 关键帧表、防压字幕公式、animIn 六种、幽灵显影坑、抽帧 QA 节奏）。
> 无论哪种片型都要守两条：① 入场动画必须在 t0 先写 `opacity=0` + 初始 pos/scale/rot key（否则 0→t0 缓慢爬升成幽灵）；② 任何缩放镜头用 `y_log = cy + (y_screen−540)/s` 复算最低元素是否压字幕板。

## 1. 工程规格
- 主合成：1920×1080，25 fps；长卷成片 42.0s（1050 帧）。
- 色彩：RGB；背景用宣纸底图 `bg_paper.jpg` 或米白纯色（约 `#F4EEE0`）；主色墨褐、朱砂红。
- 分层：每个季节/章节一个预合成或脚本分组，所有数据、标题、注释使用 **AE 原生文字层**（宋体/衬线），可编辑。
- 输出：`master = CompItem`，例如 `JIANGYUAN_MG_v5`；场景层按章节顺序叠放，通过 opacity/position 关键帧转场。

## 2. 常见时间结构（以 42s 四季长卷为例）
| 段落 | 大约时间 | 建议动效 |
| --- | --- | --- |
| 片头 | 0–6.3s | 主题字、印章、总览元素依次入场 |
| 春·制曲 | 6.3–15.1s | 花轮旋转/逐格点亮；六位制曲工 stagger 入场；说明文字逐段出现 |
| 夏·制胚 | 15.1–23.7s | 晒场大圆环旋转；三枚工艺胶囊；六边形/六格节点逐个弹出 |
| 秋·晒油 | 23.7–32.5s | 出油柱状图 3 根依次生长；色环/风味轮旋转；数据数字滚动 |
| 冬·酿香 | 32.5–38.9s | 陶缸群渐显；四柱生长；同心弧展开；年表节点点亮 |
| 终章 | 38.9–42.0s | 总结数据汇总、印章落下、淡出 |

转场核心写法（ExtendScript）：
```js
prop.setValueAtTime(t0, 0); prop.setValueAtTime(t1, 100);
// 或用 opacity 0→100；转场窗口 0.45–0.55s，前后段落重叠约 0.5s 形成连续长卷
```
用户手工修改过的 AEP 可能把 master 出入点裁到转场附近，但转场关键帧时间不变；二次音频/改版时**不要按旧脚本重建画面**，直接复用用户 AEP 或它的副本渲染帧序列。

## 3. AE ExtendScript 要点
- 启动：`"C:\Program Files\Adobe\Adobe After Effects 2023\Support Files\AfterFX.exe" -noui -r script.jsx`
- 脚本结束检查残留 `AfterFX` 进程；必要时只结束本次启动的进程。
- 导入 AI：`app.project.importFile(new ImportOptions(File(aiPath)))`；`ImportOptions` 默认导入合成/素材，按需设 `importAs`。
- 宣纸底：AI 带米白底时，在素材合成层上 `layer.blendingMode = BlendingMode.DARKEN;`（或用带透明度 PNG/SVG 导入）。
- 中文字体/文字层：使用 `comp.layers.addText("...")`，设置 `TextDocument.font`、`fontSize`、`fillColor`；不要用图片字替代。
- 保存：`app.project.save(new File(outputAepPath));`，保存前确认输出路径≠用户原件路径。

## 4. 渲染与抽帧 QA
1. 复制用户当前 AEP 为工作副本（例如 `mod_audio/jy_user_copy.aep`），只在副本上渲染。
2. 用 `aerender` 或脚本输出整段序列（TIF/PNG）到 `frames/`；核对帧数 = `时长×fps`（42s×25=1050 帧）。实测参考：1920×1080 TIFF 整段 2025 帧仅 ~3 分 04 秒（~11 fps）；单帧调用 ~20 s 几乎全是 AE 启动开销 → **一定整段渲，别逐帧调**。
3. 自动抽 8–20 帧拼 `qa_sheet.jpg`（`scripts/tif2jpg.py <tif_dir> <jpg_dir> [width]`），检查：文字是否被遮挡、花轮/胶囊是否缺字、色块是否漏边、转场是否黑帧、**入场前第一帧是否干净无幽灵**。
4. 若只改音频：**直接复用已验收的帧序列**，用 ffmpeg 重新封装音轨即可，千万不要重渲染覆盖画面。

## 5. 把音频回嵌成新 AEP
使用 `scripts/aep_add_audio.jsx`：复制并修改顶部 `CFG`，将 `AEP_IN` 指向用户 AEP 副本，`AEP_OUT` 另存新文件，`AUDIO` 里分别列「配乐 / 配音 / 音效」三条独立素材；脚本会给主合成添加独立音轨层，保留原始版本不动。
- 本轮规范：原 `jy_mg_v5.aep` 永不覆盖；派生 `jy_mg_v5_配音配乐.aep`、`jy_mg_v5_纯配乐.aep`、`jy_mg_v5_纯配乐_新年喜庆备用.aep` 等并列存在。
- 注意：AE 工程若引用工程目录外的绝对路径 AI（如 D 盘 `24工艺轮盘.ai`），交付说明需注明，换机时需一并拷贝或重链。

## 6. 展板镜头型（路线 C）速记
- 板面逻辑尺寸 = A3 3508×4960 ÷ 2 = **1754×2480**；每元素一层透明 PNG（`p{n}/L##.png`）+ 原生文字层（`size_px/2`，中心 `bbox/4`）。
- 镜头 = `[(t, s, cx, cy, ease)]`，夹取 `cy∈[540/s, 2480−540/s]`、`cx=877` if `2*960/s≥1754` else `clamp(cx, 960/s, 1754−960/s)`。
- caption 底板：单行 1240×98（py 1006，上沿 ~957）/ 双行 1240×146（py 1002，上沿 ~931）；内容底边 `y_bot` 必须满足 `cy ≤ y_bot − (931−540)/s`。
- 章节栏左列 `CHX=296`；EN 行 17px/trk200 且 ≤760 px；字幕行宽 ≤~1120 px，超宽拆两行。
- 详细见 [board-to-ae-motion.md](board-to-ae-motion.md)。