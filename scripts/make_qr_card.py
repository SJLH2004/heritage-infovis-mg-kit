# -*- coding: utf-8 -*-
"""生成「纯二维码 1200×1200」+「宣纸金框印刷卡片 900×1200 @300dpi」并可选解码自检。

实测环境：Windows + qrcode + Pillow + opencv-python。
用法：
  python make_qr_card.py --url "https://qfile.qq.com/q/xxxx" --tag "QQ闪传" ^
      --title "《凤冠诞生》" --subtitle "90 秒动画信息可视化" ^
      --caption "凤冠霞帔 · 中国婚嫁礼俗信息可视化设计" ^
      --sub "QQ 闪传 · 有效期至 2027.06.26" --short "qfile.qq.com/q/xxxx" --out-dir ./out

输出：二维码_<tag>_扫码观看.png（1200×1200，4 模块静区）
      二维码卡片_<tag>_扫码观看.png（900×1200 @300dpi，宣纸底+双金线+标题+二维码+说明）
"""
import argparse
import os

import qrcode
from qrcode.constants import ERROR_CORRECT_M
from PIL import Image, ImageDraw, ImageFont

BG = (249, 243, 231)
GOLD = (168, 121, 58)
GOLDL = (205, 166, 108)
RED = (156, 46, 38)
INK = (58, 38, 28)
INK2 = (108, 76, 54)

FONT_CANDIDATES = {
    "bold": [r"C:\Windows\Fonts\SourceHanSerifCN-Bold.otf", r"C:\Windows\Fonts\simsun.ttc"],
    "regular": [r"C:\Windows\Fonts\SourceHanSerifCN-Regular.otf", r"C:\Windows\Fonts\simsun.ttc"],
    "semi": [r"C:\Windows\Fonts\SourceHanSerifCN-SemiBold.otf", r"C:\Windows\Fonts\SourceHanSerifCN-Regular.otf"],
    "xing": [r"C:\Windows\Fonts\STXINGKA.TTF", r"C:\Windows\Fonts\simkai.ttf"],
}


def font(kind, size):
    for p in FONT_CANDIDATES[kind]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    raise FileNotFoundError("找不到可用字体，请改 FONT_CANDIDATES: %s" % kind)


def make_qr(url, path):
    qr = qrcode.QRCode(error_correction=ERROR_CORRECT_M, box_size=24, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    if img.size[0] != 1200:
        img = img.resize((1200, 1200), resample=0)
    img.save(path)
    return img


def center_text(d, y, s, fnt, fill, width=900):
    bb = d.textbbox((0, 0), s, font=fnt)
    d.text(((width - (bb[2] - bb[0])) / 2 - bb[0], y), s, font=fnt, fill=fill)


def make_card(qr_img, out_png, title, subtitle, kicker, caption, sub, short):
    W, H = 900, 1200
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    # 双金线边框
    d.rectangle([22, 22, W - 22, H - 22], outline=GOLD, width=3)
    d.rectangle([33, 33, W - 33, H - 33], outline=GOLDL, width=1)
    # 标题区
    d.rectangle([60, 68, 69, 114], fill=RED)
    d.text((84, 64), kicker, font=font("bold", 40), fill=RED)
    d.text((76, 128), title, font=font("xing", 66), fill=INK)
    d.text((62, 214), subtitle, font=font("semi", 29), fill=INK2)
    # 白色二维码区 + 金框
    d.rectangle([82, 258, 818, 990], fill=(255, 255, 255), outline=GOLD, width=2)
    qs = 600
    im.paste(qr_img.resize((qs, qs), Image.NEAREST), ((W - qs) // 2, 305))
    # 底部说明
    center_text(d, 1022, caption, font("regular", 22), INK2)
    if sub:
        center_text(d, 1064, sub, font("regular", 19), INK2)
    if short:
        center_text(d, 1102, short, font("regular", 20), (140, 96, 48))
    im.save(out_png, dpi=(300, 300))
    print("card ->", out_png, im.size)


def verify_decode(path, expected):
    try:
        import cv2
        import numpy as np
    except Exception as e:  # pragma: no cover
        print("skip decode (cv2 missing):", e)
        return
    img = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
    val, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
    print("decode:", os.path.basename(path), "->", repr(val), "OK" if val == expected else "MISMATCH")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--tag", default="二维码")
    ap.add_argument("--title", default="《凤冠诞生》")
    ap.add_argument("--subtitle", default="90 秒动画信息可视化")
    ap.add_argument("--kicker", default="扫码观看")
    ap.add_argument("--caption", default="凤冠霞帔 · 中国婚嫁礼俗信息可视化设计")
    ap.add_argument("--sub", default="QQ 闪传 · 扫码在线播放")
    ap.add_argument("--short", default="")
    ap.add_argument("--out-dir", default=os.path.dirname(os.path.abspath(__file__)))
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    qr_path = os.path.join(a.out_dir, "二维码_%s_扫码观看.png" % a.tag)
    card_path = os.path.join(a.out_dir, "二维码卡片_%s_扫码观看.png" % a.tag)
    q = make_qr(a.url, qr_path)
    short = a.short or a.url.replace("https://", "").replace("http://", "")
    make_card(q, card_path, a.title, a.subtitle, a.kicker, a.caption, a.sub, short)
    verify_decode(qr_path, a.url)
    verify_decode(card_path, a.url)


if __name__ == "__main__":
    main()