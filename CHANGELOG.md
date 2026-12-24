# Changelog

## v1.0.0 — 2026-12-24

首次公开。

- **路线 A（AI 矢量元件）**：PSD 分层干净提取 → Illustrator 描摹 AI/SVG → AE 1920×1080 / 25fps 多章节动画 → 配乐/配音/拟音 → H.264 交付与规格校验。
- **路线 C（已验收分层展板 → 逐元素镜头动画，60–90 s）**：1754×2480 逻辑板面 + 三参数摄影机 `(t, s, cx, cy, ease)` + `animIn` 入场 + 字幕板/章节栏 + 画面内字幕；含防压字幕换算公式、幽灵显影坑、QA 抽帧节奏、整段渲染耗时实测（见 `references/board-to-ae-motion.md`）。
- **声音**：`synth_foley.py` 17 个东方主题拟音；`mix_soundtrack.py` BGM + cue + 配音闪避 + 分轨；响度目标 −15.3 ~ −15.5 LUFS、真峰值 ≤ −1.0 dBFS。
- **交付**：`verify_delivery.py` 规格/编码/响度校验、`tif2jpg.py` 与 `mp4_keyframes.py` 预览抽帧、交付目录与说明规范。
- **8 个脚本 + 5 篇参考文档**，全部为实测工作流沉淀。