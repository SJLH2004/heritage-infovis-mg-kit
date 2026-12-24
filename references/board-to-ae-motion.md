# 路线 C：已验收展板 → AE 逐元素镜头动画（60–90 s 展陈/MG）

适用：已有**高完成度分层展板**（PSD/PNG 分层 + 文字清单），要做 60–90 s 展陈动画；**不推翻版式**，只叠加镜头推拉 + 入场动画 + 画面内字幕 + 配乐拟音。
实例：《凤冠霞帔信息可视化》V5 浅宣三张 A3 展板 → 81.0 s / 1920×1080 / 25 fps（2026-12，619 层，已验收）。

## 1. 资产准备

- **逻辑坐标**：展板 A3 全尺寸 3508×4960 → 板面逻辑尺寸 **1754×2480**（全尺寸 ÷2）。AE 板面合成即 1754×2480，层 PNG 若为全尺寸则合成时 Scale 50%。
- 每元素一层透明 PNG：`assets/p{n}/L##.png`；索引 `layers_index.json`（idx/name/bbox/module/cat）；文字 `texts_p{n}.json`（id/text/font/size_px/tracking/color/opacity/vertical/gap/cat/module/bbox）。
- 文字优先在 AE 重建为**原生文字层**（可逐字动效、可编辑）：
  - `size = size_px / 2`（3508 → 1754 减半）；`center = ((x0+x1)/4, (y0+y1)/4)`（bbox 是全尺寸像素 → /2 得逻辑 → /2 得中心；**÷4，不是 ÷8**）。
  - 竖排：字符用 Python 真 `"\r".join(chars)`，再经转义函数写进 JS 字符串（见 pitfalls：先转义反斜杠，再把真实 `\r`/`\n` 换成 JS 转义，否则屏幕显示字面 `\r`）。
  - 背景类文字（cat 以「背景」开头，opacity 6–8）放在图形层之前，充当暗纹/题跋底。
- **工作区必须 ASCII**：中文项目根下建 `<ascii-work>\<proj>_anim\{assets,audio,out}`，素材复制一份过去，AE 工程引 ASCII 路径。

## 2. 工程结构（单次 ExtendScript 构建）

```
FGXP_MASTER_1920x1080_25fps  (81s/25fps)
├─ BG|宣纸底 paper_1920.png
├─ ACT|A0 片头     (0–6.0s)      —— 原生文字 + 朱印 + 三段标题
├─ ACT|A1 礼序展开 (6.0–26.0s)   ┐
├─ ACT|A2 凤冠诞生 (26.0–54.5s)  ├ 幕 = 板面合成 + UI(章节栏/caption/字幕) + 镜头关键帧
├─ ACT|A3 器物串联 (54.5–76.0s)  ┘
└─ ACT|A4 终章     (76.0–81.0s)  —— 大标 + 三展板缩略带投影 + 标签
板面合成：B1_板面_1754x2480（220 层）/ B2（182）/ B3（217）
```

- 母版幕层透明度：`t0-0.5 → 0`，`t0 → 100`，`t1-0.5 → 100`，`t1 → 0`（A4 尾 0.6 s 淡出）。共一条贯穿纸底 → 幕间是「纸上换页」，不会黑场。
- 板面合成层顺序 = 展板 PSD 层序（背景/肌理 → 图形 → 照片 → 文字 → 印章）。
- 所有素材绝对路径，`aep` 交付时注明 `assets` 文件夹位置（换机需重链 `it.replace(new File(...))`）。
- 单次 build 耗时：首建 ~2 min，满层后 ~3.5–5 min；`ae2.run(body, timeout=2400)`，**后台跑**（PowerShell 工具上限 300 s 会杀掉前台命令）。

## 3. 镜头系统：三参数关键帧 + 夹取

```python
CAM = [(t, s, cx, cy, ease), ...]          # ease: "lin" 线性 / "io" 缓动
# 夹取（防露纸边）：
cy = clamp(cy, 540/s, 2480 - 540/s)
cx = 877 if 2*960/s >= 1754 else clamp(cx, 960/s, 1754 - 960/s)
# 写 Position=[cx,cy]，Scale=[s*100,s*100]，对每个 CAM 点 setValueAtTime
```

- **换算**：屏幕 y → 逻辑 `y_log = cy + (y_screen − 540)/s`；屏幕 x → `x_log = cx + (x_screen − 960)/s`。
- **防压字幕**：caption 底板上沿 screen y ≈ 957（单行板 98 高）/ 931（双行板 146 高）→ 该镜内需完整显示的最低元素底边 `y_bot` 必须满足 `cy ≤ y_bot − (931 − 540)/s`。
- **防压章节栏**：概览镜（s≈0.43）左栏占 screen x 0–380、右导览 900–1280 区，板面缩略图居中即可。
- 缩放档位：概览 0.42–0.44×；中景 0.81–1.10×；细节 1.18–1.30×。推入前 0.3–0.5 s hold，平移给 ≥1 s 线性。
- 每个镜头 cy 收紧后要按公式复算，常见翻车：卡片顶部探出字幕底板上沿 15–25 px（肉眼 1280 预览几乎看不出，全尺寸才明显）。

## 4. 入场动画体系 `animIn(kind)`

| kind | 行为 |
| --- | --- |
| `fade` | opacity 0→目标 |
| `rise` | opacity + pos 偏移 (0, +12…26) → 0 |
| `pop` | opacity + scale 基准→基准×1.25→基准（弹性） |
| `title` | 大标：scale 略放大 + 淡入 |
| `hero` | 主视觉：淡入 + 缓慢放大 |
| `spinpop` | 旋转 -8°→0 + scale 弹 |
| `wipeIn` | Linear Wipe（角度 0 = 上→下，270 = 左→右；completion 100 隐藏 → 0 显示），用于折线/带状/树脉「描线生长」 |

**铁律**：在 `t0` 必须先写 `opacity=0` **以及** pos/scale/rot 的初始基准 key，再从 `t0+dur/n … t0+dur` 打关键帧。
否则 AE 把第一个 key 向左无限延展，0→t0 整段 opacity 线性爬升 → 未入场元素在画面「幽灵显影」（本次 40 s 都在缓慢浮现才被发现）。

## 5. UI 层（Pillow 生成，make_ui.py）

| 件 | 规格 | 备注 |
| --- | --- | --- |
| `ui_plate1.png` | 1240×98 | 单行 caption：宣纸底 + 左侧朱条 28–70 + 古铜细边 + 圆角 + 投影 |
| `ui_plate2.png` | 1240×146 | 双行 caption：朱条 52–94 |
| `ui_shadow.png` | 760×1060 | 软投影，放板面缩略图下方 |
| `ui_rule.png` | 460×4 | 古铜分行线 |
| 章节栏压暗板 | 生成/或代码里做 | 概览时压暗板面 50–60%，左栏章题右栏导览 |

- caption：`py=1006`（单）/ `1002`（双）；行距 `CAP_LEAD=41`；字体 SourceHanSerifCN-SemiBold 36–38 px。行宽 ≤ 底板内宽（约 1120 px）：用 PIL + 字体文件实测字宽，**超宽就拆两行并换 ui_plate2**。
- 章节栏左列 `CHX=296`（不是 265）：中文行楷 118 px；num 28/trk160；sub 28/trk20；lead 24/trk20；EN 17/trk200 且 EN 行宽 ≤ ~760 px，否则左越界被画面裁掉（先测宽）。

## 6. QA 循环（最省时）

1. `python build_anim.py --emit-only`：确认 `warnings: 0`、body 字符数。
2. 构建（后台任务，日志重定向到 `out\build_vN.log`；轮询 `Get-Process AfterFX` 与 aep 的 LastWriteTime）。
3. 抽帧：`aerender -project ... -comp "MASTER..." -s N -e N -OMtemplate "带有 Alpha 的 TIFF 序列 " -output "out\qa\qa_[####].tif"`。
   - ⚠️ 单帧独立调用有 ~20 s 启动开销；**连续 8–32 帧几乎只花渲染时间（~1.5–3 s/帧）** → 抽帧编号按「时间 t → 帧号 N=t×25」分布，一次 aerender 传多个不连续区间或分批。
   - 转预览：`python scripts/tif2jpg.py out\qa out\qa_jpg`（1280×720，RGBA 深灰衬底）。
4. 必查帧：每幕**第一帧**（入场前是否干净）、每幕概览（去重后不应叠字/漏字）、每次推入后的**最紧构图**（内容是否压 caption / 章栏）、字幕切行处、幕间 0.5 s 转场、终章首尾。
5. 整段渲染：`aerender -s 0 -e 2024 -output "out\frames\f_[####].tif"`。实测 2025 帧 / 1920×1080 TIFF 约 **3 分 04 秒**（~11 fps），15.7 GB。**绝不要逐帧调 aerender**。
6. 编码 + 验收 + 从成片再抽 6–16 帧核对颜色（`scripts/mp4_keyframes.py`）。

## 7. 交付目录（`03_动画\`）

```
03_动画\
├─ <项目>_动画成片_1920x1080_25fps.mp4
├─ <项目>_动画说明.md          # 规格验收表 / 分幕时间表 / 镜头系统 / 声音设计 / 复现命令 / QA 记录与已知小瑕
├─ 音频\  混音母带 wav + BGM wav
├─ AE工程\ *.aep
├─ 构建脚本\ build_anim.py / make_ui.py / cues.py / ae2.py
└─ 关键帧预览\ KF01…KF16_*.jpg
```
说明里必须写：AEP 绝对路径、`out\frames\` 无损序列占多少 GB 可删、已知可接受小瑕（如幕间 0.5 s 仅剩纸底、板底页脚被 caption 压到）。

## 8. 本次实例参数（可作模板）

| 项 | 值 |
| --- | --- |
| 成片 | 81.0 s / 2025 帧 / 1920×1080 / 25 fps / H.264 CRF16 ~7.65 Mbps + AAC 192k 48k 立体声 / 73.9 MB |
| 响度 | −15.2 LUFS（封装后）/ 真峰值 −1.2 dBFS |
| 分幕 | A0 0–6.0 ｜ A1 6.0–26.0 ｜ A2 26.0–54.5 ｜ A3 54.5–76.0 ｜ A4 76.0–81.0（各 0.5 s 交叠） |
| CAM1 | 概览 0.428/877/1240 → 大环 0.830/877/1089 → 环心 1.300/740/1133 → 三书带 1.180/850/1740 → 迎亲 0.810/877/1288 → 编年 1.100/877/1989 |
| CAM2 | 概览 0.436 → 凤冠 0.860/877/1052 → 爆炸 0.850/877/1106 → 数据卡 1.100/877/1800 → 五朝 1.100/877/1985 |
| CAM3 | 概览 0.436 → 团花 1.080/877/1075 → 右栏 0.950/877/1046 → 底部 1.080/877/1808 |
| 层数 | imported 150；B1 220 / B2 182 / B3 217；A0 15 / A1 27 / A2 28 / A3 28 / A4 19；master 6 |
| 音效 | 17 个 synth_foley 音色 · 116 个 cue 点 |

## 9. 复用脚本

- `scripts/tif2jpg.py <src_tif_dir> <dst_jpg_dir> [width]`：TIFF 抽帧 → JPG 预览（默认 1280 宽）。
- `scripts/mp4_keyframes.py <mp4> <out_dir> t1 t2 ...`：从成片按时间抽关键帧 `KF01_001.2s.jpg`。