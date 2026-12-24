# 阶段三：配乐、配音、拟音与混音

## 1. 三条声音路线
| 版本 | 配音 | 配乐 | 音效 | 适用 |
| --- | --- | --- | --- | --- |
| 配音配乐版 | 男声旁白，按段落时间码对齐 | 原 BGM 在旁白处闪避 -6~-8 dB | 降低增益作点缀 | 参赛/展厅自动播放/需要讲清楚数据 |
| 纯配乐版 | 无 | 主题 BGM 连续铺满全片 | 完整主题拟音点位 | 品牌形象/氛围展映 |
| 新年喜庆备选 | 无 | 编钟/大鼓/铜锣色彩，节庆感强 | 同上 | 春节/新年活动（单独归档，标注「适合新年」） |

## 2. 主题配乐（BGM）
若有可用的 `text_to_music` 工具：输入 42s 或 46s 指令，生成 m4a 后下载并转 48k 立体声 WAV（`ffmpeg -y -i x.m4a -ar 48000 -ac 2 -c:a pcm_s16le x.wav`）。
提示词必须写清：主题对象（如「湘潭龙牌酱油，始于1740年，春制曲夏制胚秋晒油冬酿香」）、情绪（温润/厚重/怀旧/清雅）、乐器组合、BPM、四段情绪曲线、**不要歌词/人声、不要节庆锣鼓**、**从第 0 秒到片尾连续不断、不要中途静音**。
生成后先检查能量包络：若开头/中段超过 1s 静音或提前收尾，可以：
- 裁掉开头静音后再用 `atempo=原时长/42` 轻微拉伸至 42s；
- 个别瞬态峰值过高压低整体响度时，对 BGM 做柔和限幅（knee 0.55 / ceil 0.80）再混。
四种可复用风格：
1. **文人禅意（龙牌 C 版，当前主版）**：约 50 BPM，古琴、洞箫、埙、极轻琵琶泛音+暖弦乐长音，留白静谧，不用大鼓/铜锣/编钟。
2. **温润国风纪录片（龙牌原主版）**：约 60–66 BPM，古琴、洞箫、二胡、竹笛、琵琶、扬琴、大提琴+暖弦乐，岁月沉香。
3. **电影大气**：大提琴独奏+暖弦乐群+古琴洞箫+克制定音鼓，约 68 BPM，情绪递进到高潮再回落。
4. **湖湘乡土怀旧**：竹笛、二胡、扬琴、中阮，约 72 BPM，五声羽调式，家乡烟火气。
5. **婚嫁/礼俗国风纯音乐（凤冠霞帔 81 s 版，2026-12）**：`text_to_music` 指令 82 s（古筝/琵琶/笛/弦乐 + 堂鼓，庄重喜庆但克制，无歌词无人声，连续不断）→ 下载 m4a → `ffmpeg -ar 48000 -ac 2 -c:a pcm_s16le bgm.wav`（82.0 s，peak 0.811，RMS 0.093，30–40 s 偏弱、80–82 s 自然收尾）。**生成链接（aka.doubaocdn.com/s/…）会过期，返回后立即下载本地**。
   - 该版 cue 节奏（116 点）：每段转场 `paper_whoosh` 提前 0.1–0.3 s；六礼 6 节点配 `bamboo_tick`/编钟；三书横带擦除配 `paper_whoosh`；迎亲七步逐条 `wood_thump`；凤冠主视觉入场打一声 `gong`；爆炸七层逐行 `bamboo_tick`；数据卡 4 张依次；五朝 5 个剪影依次起伏用五声编钟逐级（G4→A4→C5→D5→E5）；八器 `clay_clink`（×8）；六例 6 次轻 tick；四地 4 声；终章三缩略 3 声；朱印 `seal_thud`（片头/小跋/终章各一）。
   - 混音：`mix_soundtrack.py --duration 81` → final_gain 1.036，peak 0.891，rms 0.1213；成片封装后实测 −15.2 LUFS / −1.2 dBFS，PASS。
   - 不做旁白时用**画面内原生字幕**（AE 文字层 + 浅宣 caption 底板）承担全部文字叙事，成片不烧 SRT、不出配音稿。
风格备选要保留独立文件夹与配乐纯音轨，用户选定后再替换 `05_纯配乐版` 主文件，原主版归档为 `D_原主版...`，不要删除。

## 3. 主题拟音（SFX）
`python scripts/synth_foley.py --out sfx_theme` 会生成 17 个 48k WAV：
- 五声编钟：`sfx_bian_G4/A4/C5/D5/E5/G5/C6.wav`
- `sfx_gong.wav`（低音铜锣）、`sfx_paper_whoosh.wav`（纸卷转场）、`sfx_seal_thud.wav`（朱印闷响）
- `sfx_bamboo_tick.wav`（竹梆/木鱼）、`sfx_wood_thump.wav`（木鼓）、`sfx_clay_clink.wav`（陶缸轻碰）
- `sfx_water_drop.wav`、`sfx_oil_pour.wav`、`sfx_steam.wav`、`sfx_rain.wav`

cue 编排经验（配乐版 86 点位示例）：
- 每次段落转场：`paper_whoosh`，放在转场开始前约 0.1–0.35s；
- 每段开头：一声本段主音编钟（春 G4 → 夏 A4 → 秋 C5 → 冬 D5 → 终章 C6/G5）；
- 数字/柱状/六格节点逐个出现：`bamboo_tick` 或 `wood_thump` 与动画入场同步；三根柱或四根柱用 0.20–0.30s 等间隔；
- 工艺相关：蒸煮放 `steam`、淘洗/露水放 `water_drop`、伏晒放 `rain`、出油放 `oil_pour`、陶缸群放 `clay_clink`；
- 朱印落章：`seal_thud`，片头/终章各一；
- 去节庆化：铜锣 0.50→0.30、终章 0.28→0.13，各段编钟 0.40→0.30（龙牌版参数），保留音色但不喧宾夺主。

## 4. 配音（可选）
- Windows + `edge-tts`：如 `zh-CN-YunyangNeural` 男声、`pitch=-2Hz`，按段生成 s0..s5；
- 每段旁白用 ffmpeg 转 48k 单声道，裁首尾静音，做轻压缩（mu-law，峰值 0.62），调整语速让每段落入对应场景窗口（如 s0 0.65–4.94、s1 6.90–13.56、s2 15.60–22.42、s3 24.20–31.14、s4 33.00–37.88、s5 39.20–40.96）；
- 输出配音稿 `.md`、字幕 `.srt`、时间表 `.json`，便于复核和改稿；
- 注意：纯配乐版不要复用带配音混音，必须把 `vo_only` 从总混音中剔除，重新用 BGM+SFX 混。

## 5. 混音参数（已实测）
- 工作采样：48kHz、16-bit、立体声。
- 纯配乐：BGM 目标 RMS 0.112（软限幅 knee 0.55/ceil 0.80），SFX 全局倍率 1.0，首淡入 0.22–0.30s，尾淡出 1.3–1.4s；合成后若峰值 <0.891 最多再推 1.10×。
- 配音版：BGM base RMS 0.055；配音 active RMS 0.100（峰值约 0.62）；BGM 闪避 `1-0.56*act_s`（0.28s 窗平滑、×1.6）；旧 SFX 倍率 0.50；整体峰值上限 0.891。
- 响度验收：纯配乐/配音版都做到约 **-15.3 ~ -15.5 LUFS**，真峰值 ≤ **-1.0 dBFS**（AAC 编码后可用 `ffmpeg -filter_complex ebur128=peak=true` 复核）。
- 单独脚本：`python scripts/mix_soundtrack.py --bgm ... --cues ... --sfx-dir ... --duration 42 --out ...`；带配音时附加 `--voice vo_aligned.wav`，自动切换默认参数。

## 6. 编码
```bash
ffmpeg -y -framerate 25 -i frames/f_%04d.tif -i mix.wav \
  -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart out.mp4
```
帧数应与时长一致：42s×25=1050 帧。编码后运行 `scripts/verify_delivery.py --video out.mp4`。