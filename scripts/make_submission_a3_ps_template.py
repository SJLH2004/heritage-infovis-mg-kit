# -*- coding: utf-8 -*-
"""make_submission_a3_ps_template.py —— 参考模板（从《凤冠霞帔》项目复制，路径/学生信息需按新项目改）

原说明：make_submission_a3_ps.py —— 《凤冠霞帔》A3「综合电子版」= 3 张展板 + 右下角动画视频截图（Photoshop 原生合成）

版式（黑板要求：A3，1/2 上排 + 3/视频截图下排）：
    ┌─────────────────────────────┐
    │ 报头：凤冠霞帔 · 综合展板      │
    ├───────────────┬─────────────┤
    │  板 01 六礼成约 │ 板 02 凤冠霞帔 │
    ├───────────────┼─────────────┤
    │  板 03 器物纹彩 │ 动画视频截图   │
    └───────────────┴─────────────┘

流程（Photoshop COM + JSX，遵循 psd-native-text-kit 铁律）：
  1. PIL 只做「无字装饰基底」：宣纸底 + 暗花 + 金线 + 阴影 + 面板 + 朱印（base.tif, 3508×4960@300dpi）
  2. PS 打开基底 → 置入 3 张展板 + 动画截图（各自独立图层）→ 顶层建 PS 原生可编辑文字层（COM 实测 bounds 反算对齐）
  3. PS 保存分层 PSD + 展平 JPG；Python 由 PS 展平图派生：母版 / 预览 / 3mm 出血 RGB / CMYK(tif,jpg,pdf)

用法：
  python make_submission_a3_ps.py mock   # 只出 PIL 版式预览（快，用于校版式）
  python make_submission_a3_ps.py ps     # 跑完整 Photoshop 流程 + 派生文件
"""
import os, sys, json, math, time, subprocess, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v5_kit as K5
from v5_kit import (T, TW, Cv, bg_xuan, brocade, panel, seal_paper, hr,
                    CREAM, CREAM2, MUTE, DIM, GOLD, GOLDD, GOLDHI, CINN, INK, PANEL_FILL)
from board2 import _sprite

S, LW, LH, W, H = K5.S, K5.LW, K5.LH, K5.W, K5.H
ROOT = r"<project>"
WORK = os.path.join(ROOT, r"04_预览与检查\综合版_PS")
OUT = os.path.join(ROOT, r"05_提交_学习通\04_综合电子版_A3")
VIDEO = os.path.join(ROOT, r"03_动画\FGXP_动画成片_1920x1080_25fps_V3.mp4")
# 右下角动画截图组（6 张，按全片时间顺序覆盖 片头 → 六礼成约 → 凤冠霞帔×2 → 器物纹彩 → 落款）
SHOTS = [
    (6.0,  "① 片头｜礼 · 冠 · 物三重叙事",   "00:06"),
    (17.0, "② 壹 六礼成约｜六礼大环",          "00:17"),
    (41.5, "③ 贰 凤冠霞帔｜点翠推镜",          "00:41"),
    (46.0, "④ 贰 凤冠霞帔｜七层爆炸分层",      "00:46"),
    (68.0, "⑤ 叁 器物纹彩｜龙凤呈祥团花",      "01:08"),
    (89.0, "⑥ 落款｜礼 · 冠 · 物三展板",       "01:29"),
]

BOARDS = [
    (os.path.join(ROOT, r"04_预览与检查\新版小样_V5_浅宣\V1_六礼成约_全尺寸_3508x4960.jpg"), "板 01", "六礼成约",
     "三书六礼 · 从议婚到成婚的契约网络｜顺时针礼序 01→06，三书映射六礼"),
    (os.path.join(ROOT, r"04_预览与检查\新版小样_V5_浅宣\V2_凤冠霞帔_全尺寸_3508x4960.jpg"), "板 02", "凤冠霞帔",
     "九龙九凤冠结构解剖｜七层构件 · 冠饰数据 · 命妇假借 · 五朝婚服"),
    (os.path.join(ROOT, r"04_预览与检查\新版小样_V5_浅宣\V3_器物纹彩_全尺寸_3508x4960.jpg"), "板 03", "器物纹彩",
     "八件器物与六例吉祥纹样｜谱系树 · 纹样基因 · 系统色谱 · 四地婚俗"),
]

# ---------------- 版式常量（逻辑坐标 1754×2480） ----------------
MX = 64
STRIP = (64, 24, 1690, 76)              # 顶部学生信息栏
RULE_Y = 202
TITLE_Y = 132
CONTENT_TOP = 216
COL_W, COL_H = 742, 1049
GX = 142
COLX = [MX, MX + COL_W + GX]            # 64 / 948
CAP_H = 34
ROW1_Y = CONTENT_TOP                    # 216
ROW2_Y = ROW1_Y + COL_H + 46            # 1311
FOOT_Y = 2448

# 学生信息（留空 = 版面上保留填写下划线；填入后重跑 ps 即自动排进顶栏）
# 模板：复制到新项目后修改 ROOT / STUDENT / BOARDS / SHOTS / QR_PATH（留空 = 保留填写下划线）
STUDENT = {"name": "", "sid": "", "teacher": "", "cls": ""}

PX0, PY0, PX1, PY1 = COLX[1], ROW2_Y, COLX[1] + COL_W, ROW2_Y + COL_H   # 视频面板 948,1311,1690,2360
IX = PX0 + 36                            # 984
IW = 670
# 截图组：2 列 × 3 行，16:9
SX0, SY0 = 972, 1406                     # 截图区左上
TILE_W, TILE_H = 332, 186                # 单张 16:9
TILE_GAP_X, TILE_GAP_Y = 30, 30          # 横向间距 30（2×332+30=694）；纵向行距 30 含题注
TILE_PITCH_Y = TILE_H + 30               # 216
# 二维码（QQ 闪传）：放在右下动画面板右下角，金框白底
QR_PATH = os.path.join(ROOT, r"06_二维码播放\二维码_QQ闪传_扫码观看.png")
QR_SIZE = 130
QR_X = PX1 - 28 - QR_SIZE                # 1532
QR_Y = 2178


def shot_path(t):
    return os.path.join(WORK, "shot_%05.1fs_1920x1080.png" % t)


def shot_tiles():
    """返回 [(t, caption, time_str, x, y, w, h)]"""
    out = []
    for i, (t, cap, ts) in enumerate(SHOTS):
        r, c = divmod(i, 2)
        out.append((t, cap, ts, SX0 + c * (TILE_W + TILE_GAP_X), SY0 + r * TILE_PITCH_Y, TILE_W, TILE_H))
    return out


def strip_geo():
    """顶栏四个填写位：标签 x、下划线 x0..x1
    留空时用固定均分宽度；填值后按文字实测宽度收紧前三栏，把余量让给「班级」（长班级/工作室名）。"""
    RIGHT_TXT = "信息可视化设计 · 课程作业"
    GAP = 34
    fields = (("姓名", 190, "name"), ("学号", 280, "sid"), ("指导教师", 170, "teacher"), ("班级", 190, "cls"))
    if any(STUDENT.get(k, "") for _, _, k in fields):
        right_left = 1666 - TW(RIGHT_TXT, "sans_r", 15, 0.5)
        fixed, x = 88, 88
        for lab, _w, key in fields[:3]:
            lw = TW(lab, "serif_sb", 18)
            wslot = max(76, TW(STUDENT[key], "serif_m", 19, 0.5) + 22) if STUDENT.get(key) else 110
            fixed += lw + 12 + wslot + GAP
        lw = TW("班级", "serif_sb", 18)
        cls_w = right_left - 26 - (fixed + lw + 12)
        widths = []
    else:
        widths = [w for _, w, _ in fields]
    out = []
    x = 88
    for i, (lab, wslot, key) in enumerate(fields):
        lw = TW(lab, "serif_sb", 18)
        if not widths:
            wslot = cls_w if i == 3 else max(76, TW(STUDENT[key], "serif_m", 19, 0.5) + 22) if STUDENT.get(key) else 110
        sx0, sx1 = x + lw + 12, x + lw + 12 + wslot
        out.append(dict(lab=lab, key=key, lx=x, sx0=sx0, sx1=sx1))
        x = sx1 + GAP
    # 校验：所有值不得超出各自下划线
    for g in out:
        val = STUDENT.get(g['key'], "")
        if val:
            assert TW(val, "serif_m", 19, 0.5) + 16 <= g['sx1'] - g['sx0'], '顶栏 %s 文字超宽' % g['lab']
    return out


FONT = {
    'xing': 'STXingkai', 'kai': 'STKaiti', 'li': 'STLiti',
    'serif_h': 'SourceHanSerifCN-Heavy', 'serif_b': 'SourceHanSerifCN-Bold',
    'serif_sb': 'SourceHanSerifCN-SemiBold', 'serif_m': 'SourceHanSerifCN-Medium',
    'serif_r': 'SourceHanSerifCN-Regular', 'serif_l': 'SourceHanSerifCN-Light',
    'sans_r': 'HarmonyOS_Sans_SC', 'sans_m': 'SourceHanSansCN-Medium', 'sans_l': 'SourceHanSansCN-Light',
}


# =====================================================================
# 1. 文字清单（PIL 实测墨迹 bbox → 供 PS 校准）
# =====================================================================
def wrap_cn(txt, key, size, maxw, tracking=0.0):
    lines, cur = [], ""
    for ch in txt:
        if ch == "\n":
            lines.append(cur); cur = ""; continue
        if TW(cur + ch, key, size, tracking) > maxw and cur:
            if ch in "，。；：、）》」』！？·":
                cur += ch; lines.append(cur); cur = ""; continue
            lines.append(cur); cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def measure(text, key, size, x, y, anchor='lm', tracking=0.0):
    """与 v4_kit.T 相同的摆法，返回墨迹 bbox（文档像素）"""
    sp, w, h = _sprite(text, key, size, (255, 255, 255), tracking)
    X, Y = x * S, y * S
    if anchor[0] == 'm':
        X -= w / 2.0
    elif anchor[0] == 'r':
        X -= w
    if anchor[1] == 'm':
        Y -= h / 2.0
    elif anchor[1] == 'b':
        Y -= h
    bb = sp.getchannel('A').getbbox()
    if bb is None:
        return (round(X), round(Y), round(X) + 1, round(Y) + 1, w)
    return (round(X + bb[0]), round(Y + bb[1]), round(X + bb[2]), round(Y + bb[3]), w)


class Layout:
    def __init__(self):
        self.items = []
        self.imgs = []          # (kind, path, x, y, w, h) 逻辑坐标

    def add(self, name, text, key, size, x, y, col=CREAM, anchor='lm', tracking=0.0):
        assert all(it['name'] != name for it in self.items), '重名 ' + name
        x0, y0, x1, y1, _ = measure(text, key, size, x, y, anchor, tracking)
        self.items.append(dict(name=name, text=text, key=key, size=size, x=x, y=y, anchor=anchor,
                               tracking=tracking, col=list(col), bbox=[x0, y0, x1, y1]))
        return x1 - x0          # 墨迹宽 px


def build_layout():
    L = Layout()

    # ---- 顶栏：学生信息（姓名 / 学号 / 指导教师 / 班级） ----
    for g in strip_geo():
        L.add("顶栏_%s" % g['lab'], g['lab'], "serif_sb", 18, g['lx'], 48, CREAM, 'lm')
        val = STUDENT.get(g['key'], "")
        if val:
            L.add("顶栏值_%s" % g['lab'], val, "serif_m", 19, g['sx0'] + 8, 47, CREAM, 'lm', 0.5)
    L.add("顶栏_右侧", "信息可视化设计 · 课程作业", "sans_r", 15, 1666, 49, MUTE, 'rm', 0.5)

    # ---- 报头 ----
    tw = TW("凤冠霞帔", "xing", 92)
    L.add("标题_凤冠霞帔", "凤冠霞帔", "xing", 92, MX, TITLE_Y, INK, 'lm')
    tx = MX + tw + 50
    L.add("副题", "中国婚嫁礼俗信息可视化设计 · 综合展板", "serif_sb", 30, tx, 110, CREAM, 'lm')
    L.add("副行", "礼 · 冠 · 物 —— 六礼成约 / 凤冠霞帔 / 器物纹彩", "serif_r", 21, tx, 154, MUTE, 'lm', 0.6)
    L.add("英文副题", "CHINESE WEDDING CUSTOMS INFOGRAPHICS · THREE BOARDS + 90 s MOTION", "sans_l", 13, tx, 184, DIM, 'lm', 2.0)

    # ---- 展板位置 ----
    pos = [(COLX[0], ROW1_Y), (COLX[1], ROW1_Y), (COLX[0], ROW2_Y)]
    for (path, no, name, desc), (bx, by) in zip(BOARDS, pos):
        L.imgs.append(('board', path, bx, by, COL_W, COL_H))
        cy = by + COL_H + 20
        w1 = TW(no, "serif_h", 27)
        w2 = TW("《" + name + "》", "serif_h", 27)
        L.add("题注_%s_板号" % no[-2:], no, "serif_h", 27, bx + 2, cy, CINN, 'lm')
        L.add("题注_%s_篇名" % no[-2:], "《" + name + "》", "serif_h", 27, bx + 2 + w1 + 12, cy, CREAM, 'lm')
        L.add("题注_%s_要点" % no[-2:], desc, "serif_r", 17.5, bx + 2 + w1 + 12 + w2 + 30, cy + 1, MUTE, 'lm', 0.2)

    # ---- 右下：动画截图组（6 张）+ 说明 ----
    tiles = shot_tiles()
    for i, (t, cap, ts, x, y, w, h) in enumerate(tiles):
        L.imgs.append(('shot', shot_path(t), x, y, w, h))
        assert TW(cap, "serif_m", 14.5, 0.2) + 12 + TW(ts, "sans_r", 12.5, 0.4) <= w, '题注过宽 ' + cap
        L.add("截图题注_%d" % (i + 1), cap, "serif_m", 14.5, x + 1, y + h + 16, CREAM, 'lm', 0.2)
        L.add("截图时刻_%d" % (i + 1), ts, "sans_r", 12.5, x + w - 1, y + h + 16, DIM, 'rm', 0.4)
    TY = tiles[-1][4] + TILE_H + 30 + 22               # 题注下再留白 → 正文起点（≈2082）
    w = TW("配套动画", "serif_h", 32)
    L.add("动画_栏目", "配套动画", "serif_h", 32, IX - 4, PY0 + 52, CREAM, 'lm')
    L.add("动画_栏目EN", "MOTION INFOGRAPHIC", "sans_l", 12, IX - 4 + w + 16, PY0 + 54, DIM, 'lm', 2.0)
    L.add("动画_时长", "90 s · 1920×1080", "sans_r", 14, PX1 - 92, PY0 + 54, MUTE, 'rm', 0.8)

    L.add("动画_片名", "《凤冠诞生》动画信息可视化视频", "serif_h", 23, IX, TY, CREAM, 'lm')
    L.add("动画_格式", "视频 90 s · 25 fps", "serif_h", 15.5, PX1 - 28, TY, CINN, 'rm', 0.3)
    L.add("动画_规格", "90 s · 1920×1080 · 25 fps · H.264 High / AAC 192k · 配乐与拟音", "sans_r", 15, IX, TY + 31, MUTE, 'lm', 0.4)
    body = ("以「金龙 → 金凤 → 珠花 → 翠云 → 翠口圈 → 博鬓 → 珠滴 → 落款」诞生礼序为线，"
            "六礼大环旋转、点翠推镜、七层爆炸分层、团花绽放等大元素动画贯穿全片。")
    bl = wrap_cn(body, "serif_r", 17, IW)
    assert len(bl) <= 3, bl
    by = TY + 63
    for i, ln in enumerate(bl):
        L.add("动画_正文_L%d" % (i + 1), ln, "serif_r", 17, IX, by, CREAM2, 'lm')
        by += 25
    by += 10
    for i, ln in enumerate([
        "幕次｜壹 六礼成约 · 贰 凤冠霞帔 · 叁 器物纹彩 · 片头 / 落款 首尾呼应",
        "画面｜六张截图按全片时间顺序排列，覆盖片头、三章与落款",
    ]):
        assert TW(ln, "serif_r", 16, 0.2) <= IW, 'bullet too wide: ' + ln
        L.add("动画_条目_L%d" % (i + 1), ln, "serif_r", 16, IX, by, CREAM2, 'lm', 0.2)
        by += 26
    assert by <= PY1 - 76, '动画面板正文压到底线: %s' % by
    # 右下角二维码（QQ 闪传，放在视频截图板块右下角）
    L.imgs.append(('qr', QR_PATH, QR_X, QR_Y, QR_SIZE, QR_SIZE))
    L.add("二维码_说明", "扫码观看", "serif_m", 12.5, QR_X + QR_SIZE / 2.0, QR_Y - 14, MUTE, 'mm', 0.4)
    L.add("面板_底注", "电子档：3 张展板 + 源文件 + 1 个动画信息可视化视频 + 综合展板（纸质打印）",
          "sans_r", 13.5, IX, PY1 - 46, MUTE, 'lm', 0.4)

    # ---- 页脚 ----
    L.add("页脚左", "《凤冠霞帔》综合展板 · A3 297×420 mm · 300 dpi", "sans_r", 14.5, MX, FOOT_Y, MUTE, 'lm', 0.5)
    L.add("页脚右", "中国传统婚嫁习俗信息可视化设计", "sans_r", 14.5, 1690, FOOT_Y, MUTE, 'rm', 0.5)
    return L


# =====================================================================
# 2. 无字装饰基底（PIL）：宣纸底 + 暗花 + 金线 + 阴影 + 面板 + 朱印
# =====================================================================
def build_base():
    img = bg_xuan(seed=2027, glows=[(520, 760, 720, 620, (156, 198, 204), 0.16),
                                    (1280, 820, 620, 620, (236, 200, 146), 0.18),
                                    (420, 2060, 560, 420, (236, 196, 172), 0.14)])
    brocade(img, step=106, alpha=24, col=(198, 170, 130))

    # 顶部学生信息栏
    sx0, sy0, sx1, sy1 = STRIP
    panel(img, sx0, sy0, sx1, sy1, fill=(253, 248, 238), fa=178, border=GOLD, ba=185, w=1.0, r=3, corners=False)
    cv = Cv(img); P = cv.P
    P.rect(sx0, sy0 + 20, sx0 + 5, sy1 - 20, fill=CINN, a=240)
    for g in strip_geo():
        P.line([(g['sx0'], 64), (g['sx1'], 64)], GOLD, 1.2, a=205)
    # 报头
    tw = TW("凤冠霞帔", "xing", 92)
    P.line([(MX + tw + 26, 88), (MX + tw + 26, 174)], GOLDD, 1.6, a=190)
    P.line([(MX, RULE_Y), (1690, RULE_Y)], GOLDD, 1.4, a=175)
    P.line([(MX, RULE_Y), (MX + 64, RULE_Y)], CINN, 2.4, a=235)
    cv.flush()
    seal_paper(cv, img, 1626, 86, 62, "礼")

    # 展板投影
    for (kind, path, x, y, w, h) in [('board', None, COLX[0], ROW1_Y, COL_W, COL_H),
                                     ('board', None, COLX[1], ROW1_Y, COL_W, COL_H),
                                     ('board', None, COLX[0], ROW2_Y, COL_W, COL_H)] + \
                                    [('shot', None, t[3], t[4], TILE_W, TILE_H) for t in shot_tiles()]:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(sh)
        d.rounded_rectangle([(x + 5) * S, (y + 7) * S, (x + w + 5) * S, (y + h + 7) * S], radius=6, fill=(96, 70, 42, 72))
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        img.alpha_composite(sh)

    # 右下视频面板
    panel(img, PX0, PY0, PX1, PY1, fill=(253, 248, 238), fa=190, border=GOLD, ba=220, w=1.4, r=4)
    cv = Cv(img); P = cv.P
    P.rect(PX0, PY0 + 26, PX0 + 5, PY0 + 76, fill=CINN, a=240)
    P.line([(IX, PY0 + 82), (PX1 - 30, PY0 + 82)], GOLDD, 1.1, a=150)
    P.line([(IX, PY1 - 72), (PX1 - 110, PY1 - 72)], GOLDD, 1.0, a=140)
    P.line([(MX, FOOT_Y - 24), (1690, FOOT_Y - 24)], GOLDD, 1.0, a=120)
    cv.flush()

    # 截图金色细框（略大于每张截图矩形）
    cv = Cv(img); P = cv.P
    for t in shot_tiles():
        x, y = t[3], t[4]
        P.rect(x - 2.5, y - 2.5, x + TILE_W + 2.5, y + TILE_H + 2.5, outline=GOLD, w=1.8, r=1, a=225)
        P.rect(x - 6.5, y - 6.5, x + TILE_W + 6.5, y + TILE_H + 6.5, outline=GOLDD, w=0.9, r=1, a=140)
    # 二维码金色边框（二维码图层白底会盖住内侧）
    P.rect(QR_X - 3, QR_Y - 3, QR_X + QR_SIZE + 3, QR_Y + QR_SIZE + 3, outline=GOLD, w=1.6, r=1, a=225)
    P.rect(QR_X - 6, QR_Y - 6, QR_X + QR_SIZE + 6, QR_Y + QR_SIZE + 6, outline=GOLDD, w=0.8, r=1, a=140)
    cv.flush()
    # 朱印「物」移到动画面板右上角，给二维码让出右下角
    seal_paper(cv, img, PX1 - 70, PY0 + 23, 52, "物")
    return img


# =====================================================================
# 3. 截图抽取 & mock 预览
# =====================================================================
def ensure_shots():
    os.makedirs(WORK, exist_ok=True)
    for t, _cap, _ts in SHOTS:
        p = shot_path(t)
        if not os.path.exists(p):
            cmd = [r"C:\ffmpeg\bin\ffmpeg.exe", "-y", "-ss", str(t), "-i", VIDEO,
                   "-frames:v", "1", "-pix_fmt", "rgb24", p]
            subprocess.run(cmd, check=True, capture_output=True)
    return [shot_path(t) for t, _, _ in SHOTS]


def mock_preview(L, base):
    img = base.copy()
    for kind, path, x, y, w, h in L.imgs:
        im = Image.open(path).convert("RGB").resize((int(round(w * S)), int(round(h * S))), Image.LANCZOS).convert("RGBA")
        img.paste(im, (int(round(x * S)), int(round(y * S))))
    for it in L.items:
        T(img, it['text'], it['key'], it['size'], it['x'], it['y'], tuple(it['col']), it['anchor'], it['tracking'])
    img.convert("RGB").resize((1240, round(1240 * H / W)), Image.LANCZOS).save(
        os.path.join(WORK, "_mock_preview.jpg"), quality=90)
    print("mock preview ->", os.path.join(WORK, "_mock_preview.jpg"), flush=True)


# =====================================================================
# 4. Photoshop 流程（JPEG/PNG/PSD 置入 + 原生文字层 + 保存）
# =====================================================================
def js(s):
    return json.dumps(s, ensure_ascii=False)


def write_jsx(path, code):
    with open(path, 'w', encoding='utf-8-sig', newline='\r\n') as f:
        f.write(code)


def run_ps(L, base_tif):
    import win32com.client
    os.makedirs(WORK, exist_ok=True)
    JSX = os.path.join(WORK, "jsx"); os.makedirs(JSX, exist_ok=True)
    app = win32com.client.Dispatch('Photoshop.Application')
    print('Photoshop', app.Version, 'docs', app.Documents.Count, flush=True)
    base_pil = base_tif.replace('.tif', '.png')
    final_psd = os.path.join(ROOT, r"05_提交_学习通\01_源文件\综合展板\凤冠霞帔_综合展板_A3_分层可编辑_3508x4960.psd")
    flat_jpg = os.path.join(WORK, "ps_flat_3508x4960.jpg")
    for p in (final_psd, flat_jpg):
        if os.path.exists(p):
            os.remove(p)

    # ---- JSX 1: 新建文档 + 置入基底/展板/截图 ----
    placements = []
    for kind, path, x, y, w, h in L.imgs:
        if kind == 'shot':
            nm = "动画截图_%s" % os.path.basename(path).split('_')[1]
        elif kind == 'board':
            tag = os.path.basename(path)[:2]
            nm = "展板_%s" % tag
        elif kind == 'qr':
            nm = "二维码_QQ闪传"
        placements.append(dict(path=path.replace('\\', '/'), name=nm, x=x * S, y=y * S, w=w * S, h=h * S))
    p1 = os.path.join(JSX, "01_place.jsx")
    code1 = '''#target photoshop
app.displayDialogs = DialogModes.NO;
app.preferences.rulerUnits = Units.PIXELS;
var __ret = "";
try {
    while (app.documents.length > 0) { app.activeDocument.close(SaveOptions.DONOTSAVECHANGES); }
    var doc = app.open(new File(%s));
    doc.activeLayer.isBackgroundLayer = false;
    var baseLay = doc.activeLayer;
    baseLay.name = "00_宣纸底_版式装饰(金线·面板·朱印)";
    var pls = %s;
    for (var i = 0; i < pls.length; i++) {
        var p = pls[i];
        var src = app.open(new File(p.path));
        var dup = src.activeLayer.duplicate(doc, ElementPlacement.PLACEATBEGINNING);
        src.close(SaveOptions.DONOTSAVECHANGES);
        app.activeDocument = doc;
        doc.activeLayer = dup;
        dup.name = p.name;
        var b = dup.bounds;
        var cw = b[2].as("px") - b[0].as("px"), ch = b[3].as("px") - b[1].as("px");
        dup.resize(p.w / cw * 100, p.h / ch * 100, AnchorPosition.TOPLEFT);
        b = dup.bounds;
        dup.translate(p.x - b[0].as("px"), p.y - b[1].as("px"));
        b = dup.bounds;
        __ret += p.name + " bounds " + b[0].as("px") + "," + b[1].as("px") + "," + b[2].as("px") + "," + b[3].as("px") + "\\n";
    }
    __ret += "DOC " + doc.width.as("px") + "x" + doc.height.as("px") + " res " + doc.resolution;
} catch(e) { __ret = "ERR:" + e.message; }
__ret;
''' % (js(base_tif.replace('\\', '/')), json.dumps(placements, ensure_ascii=False))
    write_jsx(p1, code1)
    ret = str(app.DoJavaScriptFile(p1))
    print('place:', ret[:600], flush=True)
    if ret.startswith('ERR:'):
        raise RuntimeError(ret)

    # ---- JSX 2: 建文字组 + 初版 + 实测 + 校准 ----
    items_js = []
    for it in L.items:
        x0, y0, x1, y1 = it['bbox']
        px = it['size'] * S
        items_js.append(dict(n=it['name'], t=it['text'], f=FONT[it['key']], s=px * 72.0 / 300.0,
                             x=(x0 + x1) / 2.0 if it['anchor'][0] == 'm' else (x0 if it['anchor'][0] == 'l' else x1),
                             y=y0 + 0.85 * px, k=int(round(it['tracking'] / it['size'] * 1000.0)),
                             r=it['col'][0], g=it['col'][1], b=it['col'][2],
                             an=it['anchor'][0], tb=[x0, y0, x1, y1]))
    GNAME = '99_文字_可编辑_原生文字层(PS文字层)'
    rows_js = json.dumps(items_js, ensure_ascii=False)
    p2 = os.path.join(JSX, "02_text_create_and_adjust.jsx")
    code2 = '''#target photoshop
app.displayDialogs = DialogModes.NO;
app.preferences.rulerUnits = Units.PIXELS;
var __ret = "";
function __work() {
    var doc = app.activeDocument;
    try { var old = doc.layerSets.getByName(%s); old.remove(); } catch(e) {}
    var grp = doc.layerSets.add();
    grp.name = %s;
    var items = %s;
    for (var i = 0; i < items.length; i++) {
        var it = items[i];
        var lay = grp.artLayers.add();
        lay.kind = LayerKind.TEXT;
        lay.name = it.n;
        var ti = lay.textItem;
        ti.contents = it.t;
        ti.font = it.f;
        ti.size = UnitValue(it.s, "pt");
        ti.direction = Direction.HORIZONTAL;
        try { ti.justification = Justification.LEFT; } catch(e) {}
        if (it.k != 0) { ti.tracking = it.k; }
        var c = new SolidColor();
        c.rgb.red = it.r; c.rgb.green = it.g; c.rgb.blue = it.b;
        ti.color = c;
        ti.position = [it.x, it.y];
    }
    // 实测 → 校准（两轮：对齐水平锚点 + 顶边）
    var out = [];
    for (var pass = 0; pass < 2; pass++) {
        for (var i = 0; i < items.length; i++) {
            var it = items[i];
            var l = grp.artLayers.getByName(it.n);
            var b = l.bounds;
            var l0 = b[0].as("px"), t0 = b[1].as("px"), r0 = b[2].as("px");
            var dx = 0, dy = 0;
            if (it.an == "l") { dx = it.tb[0] - l0; }
            else if (it.an == "r") { dx = it.tb[2] - r0; }
            else { dx = (it.tb[0] + it.tb[2]) / 2 - (l0 + r0) / 2; }
            dy = it.tb[1] - t0;
            if (Math.abs(dx) > 0.01 || Math.abs(dy) > 0.01) {
                var p = l.textItem.position;
                l.textItem.position = [p[0].as("px") + dx, p[1].as("px") + dy];
            }
        }
    }
    for (var i = 0; i < items.length; i++) {
        var l = grp.artLayers.getByName(items[i].n);
        var b = l.bounds;
        out.push(items[i].n + "\\t" + b[0].as("px").toFixed(1) + "\\t" + b[1].as("px").toFixed(1) + "\\t" + b[2].as("px").toFixed(1) + "\\t" + b[3].as("px").toFixed(1) + "\\t" + l.textItem.font + "\\t" + (l.textItem.size.as("pt") * 300 / 72).toFixed(1) + "\\t" + items[i].tb.join(","));
    }
    __ret = out.join("\\n");
}
var __oldHist = app.preferences.numberOfHistoryStates;
app.preferences.numberOfHistoryStates = 1;
try { app.activeDocument.suspendHistory("text_work", "__work()"); } catch(e) { __ret = "ERR:" + e.message; }
app.preferences.numberOfHistoryStates = __oldHist;
__ret;
''' % (js(GNAME), js(GNAME), rows_js)
    write_jsx(p2, code2)
    t = time.time()
    ret2 = str(app.DoJavaScriptFile(p2))
    if ret2.startswith('ERR:'):
        raise RuntimeError('text jsx: ' + ret2[:400])
    lines = [ln.split('\t') for ln in ret2.strip().split('\n') if ln.strip()]
    if len(lines) != len(items_js):
        raise RuntimeError('text rows %d vs %d' % (len(lines), len(items_js)))
    maxerr = 0.0
    log = ['== A3综合展板 文字层 %d  (%.1fs)' % (len(lines), time.time() - t)]
    badfont = []
    for p in lines:
        nm, l, tp, r, b = p[0], float(p[1]), float(p[2]), float(p[3]), float(p[4])
        fb = p[5]; sz = float(p[6])
        tb = [float(v) for v in p[7].split(',')]
        it = next(i for i in items_js if i['n'] == nm)
        if fb.replace(' ', '') != it['f'].replace(' ', ''):
            badfont.append((nm, it['f'], fb))
        ex = {'l': l - tb[0], 'r': r - tb[2]}.get(it['an'], (l + r) / 2 - (tb[0] + tb[2]) / 2)
        ey = tp - tb[1]
        maxerr = max(maxerr, abs(ex), abs(ey))
        log.append('%-22s %-24s px=%5.1f | tgt(%5d,%5d) got(%6.1f,%6.1f) d(%+5.1f,%+5.1f) | w %5d->%6.1f | %s' % (
            nm, it['f'], sz, tb[0], tb[1], l, tp, ex, ey, tb[2] - tb[0], r - l, it['t'][:22]))
    log.append('max |d| = %.2f px ; 字体回退: %s' % (maxerr, badfont[:6]))
    print('\n'.join(log[-3:]), flush=True)
    open(os.path.join(WORK, 'ps_apply_text.log'), 'w', encoding='utf-8').write('\n'.join(log))

    # ---- JSX 3: 保存 PSD + 展平 JPG ----
    p3 = os.path.join(JSX, "03_save.jsx")
    code3 = '''#target photoshop
app.displayDialogs = DialogModes.NO;
var doc = app.activeDocument;
var nTxt = 0;
try { nTxt = doc.layerSets.getByName(%s).artLayers.length; } catch(e) {}
var po = new PhotoshopSaveOptions(); po.layers = true; po.embedColorProfile = false;
doc.saveAs(new File(%s), po, false, Extension.LOWERCASE);
var dup = doc.duplicate("flat_export", true);
dup.flatten();
var jo = new JPEGSaveOptions(); jo.quality = 12; jo.embedColorProfile = true;
dup.saveAs(new File(%s), jo, true, Extension.LOWERCASE);
dup.close(SaveOptions.DONOTSAVECHANGES);
app.activeDocument = doc;
doc.close(SaveOptions.DONOTSAVECHANGES);
"OK textLayers=" + nTxt;
''' % (js(GNAME), js(final_psd.replace('\\', '/')), js(flat_jpg.replace('\\', '/')))
    write_jsx(p3, code3)
    ret3 = str(app.DoJavaScriptFile(p3))
    print('save:', ret3, flush=True)
    if ret3.startswith('ERR:'):
        raise RuntimeError(ret3)
    return final_psd, flat_jpg, nTxt if False else ret3, maxerr


# =====================================================================
# 5. 由 PS 展平图派生交付文件（母版 / 预览 / 3mm 出血 / CMYK / PDF）
# =====================================================================
def derive_outputs(flat_jpg):
    os.makedirs(OUT, exist_ok=True)
    flat = Image.open(flat_jpg).convert("RGB")
    assert flat.size == (W, H), flat.size
    master_path = os.path.join(OUT, "凤冠霞帔_综合展板_A3_母版_3508x4960.jpg")
    shutil.copyfile(flat_jpg, master_path)
    flat.resize((1240, round(1240 * H / W)), Image.LANCZOS).save(
        os.path.join(OUT, "凤冠霞帔_综合展板_A3_预览.jpg"), quality=92)
    flat.save(os.path.join(OUT, "凤冠霞帔_综合展板_A3_母版_3508x4960.png"))

    # 3mm 出血（四边各 35 px 纸边延伸）
    BL = 35
    BW, BH = W + 2 * BL, H + 2 * BL
    arr = np.asarray(flat)
    big = np.empty((BH, BW, 3), np.uint8)
    big[BL:BL + H, BL:BL + W] = arr
    big[:BL, BL:BL + W] = arr[0:1]
    big[BL + H:, BL:BL + W] = arr[-1:]
    big[:, :BL] = big[:, BL:BL + 1]
    big[:, BL + W:] = big[:, BL + W - 1:BL + W]
    bleed = Image.fromarray(big, "RGB")
    bleed.save(os.path.join(OUT, "凤冠霞帔_综合展板_A3_印刷稿_3mm出血_RGB_300dpi.jpg"), quality=95, dpi=(300, 300), subsampling=0)
    cmyk = bleed.convert("CMYK")
    cmyk.save(os.path.join(OUT, "凤冠霞帔_综合展板_A3_印刷稿_3mm出血_CMYK_300dpi.tif"), compression="tiff_lzw", dpi=(300, 300))
    cmyk.save(os.path.join(OUT, "凤冠霞帔_综合展板_A3_印刷稿_3mm出血_CMYK_300dpi.jpg"), quality=95, dpi=(300, 300))
    cmyk.save(os.path.join(OUT, "凤冠霞帔_综合展板_A3_印刷稿_3mm出血_CMYK.pdf"), resolution=300.0)
    print("derived outputs ok", flat.size, '->', OUT, flush=True)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'mock'
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    ensure_shots()
    L = build_layout()
    print('items', len(L.items), 'imgs', len(L.imgs), flush=True)
    base_png = os.path.join(WORK, "a3_base_decor.png")
    base = build_base()
    base.convert("RGB").save(base_png, dpi=(300, 300))
    print('base ->', base_png, flush=True)
    if mode == 'mock':
        mock_preview(L, base)
        return
    base_tif = os.path.join(WORK, "a3_base_decor.tif")
    base.convert("RGB").save(base_tif, compression="tiff_lzw", dpi=(300, 300))
    final_psd, flat_jpg, ret3, maxerr = run_ps(L, base_tif)
    print('PS:', ret3, 'maxerr', round(maxerr, 2), 'px', flush=True)
    derive_outputs(flat_jpg)
    # 另存一份展板板面图层副本参照（PS 展平 JPG 保留在工作区）


if __name__ == '__main__':
    main()