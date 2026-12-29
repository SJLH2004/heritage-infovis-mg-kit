# heritage-infovis-mg-kit

**非遗 / 老字号 / 传统文化信息可视化海报 → AI 矢量 → AE 动态长卷的全流程工具包。**

**Turn a heritage infographic poster into vector assets and a scripted After Effects motion piece — including the 60–90 s "accepted exhibition board → camera-driven film" route.**

从一张 A3/300dpi 分层 PSD 与终稿海报出发：提取干净图层 → Illustrator 描摹为无位图 AI/SVG → AE 原生文字层 + 脚本化关键帧多章节动画 → 主题配乐 / 配音 / 拟音混音 → 成片规格校验与交付包打包。

---

### English overview

A full pipeline skill for intangible-heritage / traditional-culture infographics turned into motion:

- **PSD → vector**: list and export clean PSD layers (`psd_layer_export.py`), then trace to native AI + SVG with Illustrator (`trace_illustrator.py`), reference bitmaps removed.
- **AE build & render**: two routes — (A) AI vector assets in a 1920×1080 / 25 fps multi-chapter comp; (C) an already-accepted exhibition board (1754×2480 logical board) animated with a three-parameter camera `(t, s, cx, cy, ease)` + per-element `animIn` entrances + in-frame caption plates, 60–90 s.
- **Sound**: 17 synthesised oriental foley cues (`synth_foley.py`), BGM prompt templates and mix targets (`mix_soundtrack.py`), optional voice-over ducking, stems output.
- **Delivery**: ffmpeg H.264 encode, loudness / spec verification (`verify_delivery.py`), frame previews (`tif2jpg.py`, `mp4_keyframes.py`), a packaged handoff folder with manifest.

Hard rules that came from real failures: `animIn` must pin `opacity=0` and initial pos/scale keys at `t0` (else "ghost fade-in"); text centres are `bbox/4` not `/8`; escape `\r` before injecting JSX; `aerender` single-frame calls cost ~20 s each — render the whole range in one call (2025 frames 1080p TIFF in 3 min 04 s); never let a camera push cover the caption plate.

## 适用场景

- 非遗、老字号、节令/四季、地域文化主题的信息可视化海报要做动态长卷、MG 动画或展映视频
- 已有**验收定稿的分层展板**（PSD/PNG + 文字清单），要做 60–90 s 展陈动画（不推翻版式，只做镜头 + 入场 + 字幕 + 配乐）——走路线 C
- 已有 A3/300dpi 分层 PSD 与终稿 PNG，需要提取干净图层并转为 AI/SVG 矢量
- 需要给成片做配音、主题配乐、拟音音效，或出多风格配乐备选并归档版本
- 需要整理成可发布、可交接的项目文件夹与说明文档

## 怎么用

1. 读 `SKILL.md`（路由 + 不可妥协的规则 + 标准流程）
2. 按需读 `references/`：

| 文件 | 什么时候读 |
|---|---|
| `references/psd-to-ai.md` | PSD 分层提取与 Illustrator 描摹的取舍 |
| `references/ae-build.md` | 路线 A：时间结构、关键帧转场、aerender 与抽帧 QA |
| `references/board-to-ae-motion.md` | 路线 C：已验收展板 → 逐元素镜头动画（坐标体系、摄影机、`animIn`、防压字幕公式、QA、耗时） |
| `references/audio.md` | 配乐风格模板、cue 编排、混音增益与响度目标、版本策略 |
| `references/delivery.md` | 交付目录结构、说明文档与验收清单 |
| `references/ring-layout-and-audio-swap.md` | 环图/花轮排布与配乐换风格：等角均布、匾额题签+五瓣花轮、AEP 配乐/音效分轨、流拷贝换混音 |
| `references/course-submission-a3-qr.md` | 课程作业提交链路：A3 综合展板（PS 原生文字层 + 独立图片层）、学习通提交包、二维码/卡片生成与扫码平台限制 |

## 脚本

| 脚本 | 作用 | 依赖 |
|---|---|---|
| `scripts/psd_layer_export.py` | 列 PSD 图层 / 导出指定层透明 PNG | psd-tools、Pillow |
| `scripts/trace_illustrator.py` | Illustrator 描摹，输出无位图 AI + SVG | Windows、pywin32、Illustrator |
| `scripts/synth_foley.py` | 合成 17 个东方主题 WAV 音效 | numpy |
| `scripts/mix_soundtrack.py` | BGM + 音效（+ 配音闪避）混音与分轨 | numpy |
| `scripts/aep_add_audio.jsx` | 向 AE 主合成添加独立音频层并另存副本 | AE 2023 |
| `scripts/verify_delivery.py` | 校验成片规格、编码与响度 | ffmpeg、ffprobe |
| `scripts/tif2jpg.py` | AE 抽帧 TIFF 目录 → JPG 预览 | Pillow |
| `scripts/mp4_keyframes.py` | 成片按时间点抽关键帧 `KF##_t.jpg` | ffmpeg |
| `scripts/aep_check_layers.jsx` | 只读：列出 AEP 主合成全部图层（hasAudio / audioActive / 入出点）写日志 | AE 2023 |
| `scripts/make_qr_card.py` | 生成纯二维码 + 宣纸金框卡片并解码自检 | qrcode、Pillow、opencv-python |
| `scripts/make_submission_a3_ps_template.py` | A3 综合展板（展板 + 截图 + 学生信息 + 二维码）PS 原生合成模板 | Photoshop 24.2、pywin32、Pillow |

## 环境

Windows + Adobe After Effects 2023 + Illustrator（描摹路线）+ Python 3.9+（`psd-tools`、Pillow、numpy、pywin32）+ ffmpeg。

## 自检

```bash
python selftest.py
```

不需要 AE / Illustrator：脚本编译、SKILL.md 结构、参考文档齐全、个人路径扫描。

## 许可

MIT