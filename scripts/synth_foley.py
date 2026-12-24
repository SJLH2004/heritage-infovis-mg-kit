# -*- coding: utf-8 -*-
"""合成一套「东方非遗/老字号」主题拟音音效（17 个 48kHz 立体声 WAV）。

用法：
  python synth_foley.py --out sfx_theme --sr 48000 --seed 20261217

生成：五声编钟 G4/A4/C5/D5/E5/G5/C6、低音铜锣、纸卷 whoosh、印章闷响、竹梆 tick、
陶缸轻碰、水滴、倒油、蒸汽/风、细雨、木鼓 thump。全部 numpy 程序合成，无人声、无版权素材。
依赖：numpy。
"""
import argparse
import os
import wave

import numpy as np


def build(out_dir: str, SR: int = 48000, seed: int = 20261217) -> list[str]:
    os.makedirs(out_dir, exist_ok=True)
    rng = np.random.default_rng(seed)

    def save(name, a, peak=0.8):
        if a.ndim == 1:
            a = np.stack([a, a], axis=1)
        m = np.max(np.abs(a)) + 1e-9
        a = a / m * peak
        x = np.clip(a * 32767, -32768, 32767).astype(np.int16)
        w = wave.open(os.path.join(out_dir, name), "wb")
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(x.tobytes())
        w.close()

    def t(d):
        return np.arange(int(SR * d), dtype=np.float32) / SR

    def ade(d, a=0.004, dec=0.25):
        tt = t(d)
        env = np.minimum(tt / a, 1.0) * np.exp(-tt / dec)
        return tt, env.astype(np.float32)

    def noise(d):
        return rng.standard_normal(int(SR * d)).astype(np.float32)

    def lowpass(x, cut):
        y = np.empty_like(x)
        a = 1 - np.exp(-2 * np.pi * cut / SR)
        s = 0.0
        for i in range(len(x)):
            s += a * (x[i] - s)
            y[i] = s
        return y

    def highpass(x, cut):
        return x - lowpass(x, cut)

    def bell(freq, dur=1.6, dec=0.55, partials=None):
        tt = t(dur)
        y = np.zeros_like(tt)
        if partials is None:
            partials = [(1.0, 1.0), (2.01, 0.42), (2.98, 0.22), (4.18, 0.12), (5.45, 0.07), (6.8, 0.04)]
        for k, amp in partials:
            f = freq * k
            yy = np.sin(2 * np.pi * f * tt + 0.3 * k) * np.exp(-tt / (dec / (0.6 + k * 0.28)))
            y += amp * yy
        y *= np.minimum(tt / 0.004, 1.0)
        L = y * 0.94 + np.roll(y, 17) * 0.06
        R = y * 0.94 + np.roll(y, 23) * 0.06
        return np.stack([L, R], axis=1)

    # 五声编钟
    for nm, f in [("bian_G4", 392.0), ("bian_A4", 440.0), ("bian_C5", 523.25), ("bian_D5", 587.33),
                  ("bian_E5", 659.25), ("bian_G5", 783.99), ("bian_C6", 1046.5)]:
        save(f"sfx_{nm}.wav", bell(f, 1.9, 0.6), 0.75)

    # 低音铜锣
    tt = t(3.2)
    y = np.zeros_like(tt)
    for k, amp, dec in [(1, 1.0, 1.7), (1.48, 0.5, 1.2), (2.03, 0.35, 0.9), (2.74, 0.22, 0.6), (3.76, 0.14, 0.45), (5.1, 0.09, 0.3)]:
        y += amp * np.sin(2 * np.pi * 82 * k * tt + 0.7 * k) * np.exp(-tt / dec)
    shimmer = highpass(noise(3.2), 2000) * np.exp(-tt / 0.5) * 0.12
    y = (y + shimmer) * np.minimum(tt / 0.01, 1.0)
    save("sfx_gong.wav", np.stack([y, y * 0.98], axis=1), 0.72)

    # 纸卷展开 whoosh 0.8s
    d = 0.8
    tt = t(d)
    n = noise(d)
    env = (np.sin(np.pi * np.minimum(tt / d, 1)) ** 1.6).astype(np.float32)
    k = max(1, int(SR / 1800))
    smooth = np.convolve(n, np.ones(k) / k, mode="same")
    n2 = n - smooth
    flut = (1 + 0.35 * np.sin(2 * np.pi * 13 * tt + 0.4) + 0.2 * np.sin(2 * np.pi * 21 * tt)).astype(np.float32)
    y = n2 * env * flut * 0.5
    L = y * (0.65 + 0.35 * np.sin(np.pi * tt / d))
    R = y * np.roll(L, 60)
    save("sfx_paper_whoosh.wav", np.stack([L, R], axis=1), 0.55)

    # 印章闷响
    tt, env = ade(0.42, 0.002, 0.07)
    y = np.sin(2 * np.pi * 86 * tt) * env + 0.35 * lowpass(noise(0.42), 500) * env
    save("sfx_seal_thud.wav", y, 0.8)

    # 木鱼/竹梆 tick
    tt, env = ade(0.11, 0.001, 0.022)
    y = np.sin(2 * np.pi * 880 * tt) * env * 0.8 + np.sin(2 * np.pi * 1760 * tt) * env * 0.25
    save("sfx_bamboo_tick.wav", y, 0.7)

    # 陶缸轻碰
    tt, env = ade(0.55, 0.001, 0.085)
    y = np.zeros_like(tt)
    for f, a, d2 in [(620, 1.0, 0.05), (1190, 0.6, 0.035), (1880, 0.4, 0.025), (2610, 0.2, 0.018)]:
        y += a * np.sin(2 * np.pi * f * tt + 0.2) * np.exp(-tt / d2)
    y *= np.minimum(tt / 0.002, 1.0)
    save("sfx_clay_clink.wav", y, 0.62)

    # 水滴 + 回声滴
    tt, env = ade(0.32, 0.002, 0.06)
    f = 1050 + 900 * np.exp(-tt / 0.03)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * env
    tt2, env2 = ade(0.2, 0.002, 0.04)
    f2 = 1250 + 700 * np.exp(-tt2 / 0.025)
    y2 = np.sin(2 * np.pi * np.cumsum(f2) / SR) * env2 * 0.35
    out = np.zeros(int(SR * 0.55), dtype=np.float32)
    out[:len(y)] += y
    i = int(0.22 * SR)
    out[i:i + len(y2)] += y2
    save("sfx_water_drop.wav", out, 0.55)

    # 油/液体倾倒 1.4s
    d = 1.4
    tt = t(d)
    n = highpass(lowpass(noise(d), 2200), 350)
    env = np.minimum(tt / 0.08, 1) * np.exp(-np.maximum(tt - 0.85, 0) / 0.18)
    bub = np.zeros_like(tt)
    for _ in range(22):
        st = rng.uniform(0.05, 1.0)
        ln = rng.uniform(0.025, 0.06)
        f0 = rng.uniform(350, 650)
        i0 = int(st * SR)
        i1 = min(len(tt), i0 + int(ln * SR))
        if i1 > i0:
            ts = tt[i0:i1]
            f = f0 * (1 + 1.5 * (ts - ts[0]) / ln)
            bub[i0:i1] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-(ts - ts[0]) / 0.018) * 0.35
    save("sfx_oil_pour.wav", n * 0.25 * env + bub * env, 0.55)

    # 蒸汽/风 1.0s
    d = 1.0
    tt = t(d)
    env = (np.sin(np.pi * tt / d) ** 1.2).astype(np.float32)
    save("sfx_steam.wav", highpass(noise(d), 1800) * env * 0.28, 0.4)

    # 细雨 2.6s
    d = 2.6
    tt = t(d)
    base = highpass(lowpass(noise(d), 5200), 900) * 0.12
    env = (np.minimum(tt / 0.3, 1) * np.minimum((d - tt) / 0.5, 1)).astype(np.float32)
    drops = np.zeros_like(tt)
    for _ in range(70):
        i0 = int(rng.uniform(0, 2.4) * SR)
        ln = int(0.012 * SR)
        if i0 + ln < len(tt):
            ts = tt[:ln]
            f = rng.uniform(900, 2600)
            drops[i0:i0 + ln] += np.sin(2 * np.pi * f * ts) * np.exp(-ts / 0.004) * rng.uniform(0.08, 0.22)
    save("sfx_rain.wav", (base + drops) * env, 0.35)

    # 木鼓 thump
    tt, env = ade(0.55, 0.002, 0.11)
    y = np.sin(2 * np.pi * 72 * tt) * env + 0.25 * np.sin(2 * np.pi * 144 * tt) * env
    save("sfx_wood_thump.wav", y, 0.8)

    return sorted(os.listdir(out_dir))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="sfx_theme")
    ap.add_argument("--sr", type=int, default=48000)
    ap.add_argument("--seed", type=int, default=20261217)
    a = ap.parse_args()
    files = build(a.out, a.sr, a.seed)
    print("generated", len(files), "files ->", os.path.abspath(a.out))
    print("\n".join(files))