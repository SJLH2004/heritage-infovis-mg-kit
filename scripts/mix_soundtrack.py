# -*- coding: utf-8 -*-
"""把 BGM、拟音 cue 列表、（可选）配音混成 48kHz 立体声成片音轨，并输出分轨。

用法（纯配乐）：
  python mix_soundtrack.py --bgm bgm.wav --cues cues.json --sfx-dir sfx_theme \
      --duration 42 --out mix_music.wav --stems-dir stems

用法（配音 + 配乐闪避 + 音效）：
  python mix_soundtrack.py --bgm bgm.wav --voice vo_aligned.wav --cues cues.json --sfx-dir sfx_theme \
      --duration 42 --out mix_voice.wav --stems-dir stems_voice

输入要求：48kHz / 16-bit PCM WAV（单声道或立体声）。其他格式先用 ffmpeg 转换：
  ffmpeg -y -i in.m4a -ar 48000 -ac 2 -c:a pcm_s16le out.wav

cues.json 格式（对象或数组）：
  [{"file":"sfx_bian_G4.wav","t":6.8,"gain":0.3,"pan":-0.25,"note":"春·小节编钟"}, ...]
  pan ∈ [-1,1]；左右声道按 pan 衰减。没有 cues 可只做 BGM 归一化与收尾。
"""
import argparse
import json
import os
import wave

import numpy as np


def read_wav(path, sr):
    w = wave.open(path, "rb")
    ch, sr_in, sw = w.getnchannels(), w.getframerate(), w.getsampwidth()
    raw = w.readframes(w.getnframes())
    w.close()
    if sw != 2 or sr_in != sr:
        raise ValueError(f"{path}: 需要 {sr}Hz/16-bit WAV，实际 {sr_in}Hz/{sw * 8}-bit；请先用 ffmpeg 转换")
    a = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if ch == 1:
        a = np.repeat(a[:, None], 2, axis=1)
    else:
        a = a.reshape(-1, ch)[:, :2]
    return a


def rms(x):
    return float(np.sqrt(np.mean(x * x) + 1e-12))


def rms_active(x, thr=0.004):
    m = np.abs(x) > thr
    return float(np.sqrt(np.mean(x[m] ** 2) + 1e-12)) if m.any() else 0.0


def save_wav(path, a, sr):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    x = np.clip(a * 32767.0, -32768, 32767).astype(np.int16)
    w = wave.open(path, "wb")
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(x.tobytes())
    w.close()


def fit_len(a, n):
    if len(a) < n:
        return np.vstack([a, np.zeros((n - len(a), 2), dtype=np.float32)])
    return a[:n].copy()


def soft_limit(x, knee=0.55, ceil=0.80):
    ab = np.abs(x)
    over = ab > knee
    if not over.any():
        return x.astype(np.float32)
    return np.where(over, np.sign(x) * (knee + (ceil - knee) * np.tanh((ab - knee) / (ceil - knee))), x).astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bgm", required=True)
    ap.add_argument("--voice", default="", help="可选：已与画面时间对齐的配音 WAV（单声道/立体声）")
    ap.add_argument("--cues", default="")
    ap.add_argument("--sfx-dir", default="")
    ap.add_argument("--duration", type=float, required=True)
    ap.add_argument("--sr", type=int, default=48000)
    ap.add_argument("--out", required=True)
    ap.add_argument("--stems-dir", default="")
    ap.add_argument("--bgm-rms", type=float, default=None, help="纯配乐默认 0.112；带配音默认 0.055")
    ap.add_argument("--vo-rms", type=float, default=0.10, help="配音有效段目标 RMS（带配音模式）")
    ap.add_argument("--sfx-gain", type=float, default=None, help="音效全局倍率：纯配乐 1.0；带配音 0.5")
    ap.add_argument("--duck", type=float, default=0.56, help="配音对配乐的闪避深度 0~1")
    ap.add_argument("--ceiling", type=float, default=0.891, help="峰值上限（约 -1 dBFS）")
    ap.add_argument("--max-boost", type=float, default=1.10, help="未触顶时最多再推高的倍率")
    ap.add_argument("--fade-in", type=float, default=0.25)
    ap.add_argument("--fade-out", type=float, default=None, help="默认纯配乐 1.3s、带配音 0.55s")
    args = ap.parse_args()

    sr, N = args.sr, int(round(args.sr * args.duration))
    voiced = bool(args.voice)
    bgm_rms = args.bgm_rms if args.bgm_rms is not None else (0.055 if voiced else 0.112)
    sfx_gain = args.sfx_gain if args.sfx_gain is not None else (0.5 if voiced else 1.0)
    fade_out = args.fade_out if args.fade_out is not None else (0.55 if voiced else 1.3)

    # 1) BGM
    bgm = fit_len(read_wav(args.bgm, sr), N)
    bgm *= bgm_rms / rms(bgm)
    fi, fo = int(args.fade_in * sr), int(fade_out * sr)
    if fi > 0:
        bgm[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)[:, None]
    if fo > 0:
        bgm[-fo:] *= (np.linspace(1, 0, fo, dtype=np.float32) ** 1.2)[:, None]
    bgm = soft_limit(bgm)

    # 2) 配音 + 闪避
    vo = np.zeros((N, 2), dtype=np.float32)
    if voiced:
        v = fit_len(read_wav(args.voice, sr), N)
        if rms_active(v) > 0:
            v *= args.vo_rms / rms_active(v)
        vo = v
        act = (np.abs(vo[:, 0]) > 0.006).astype(np.float32)
        win = int(0.28 * sr)
        h = np.hanning(win).astype(np.float32)
        h /= h.sum()
        act_s = np.clip(np.convolve(act, h, mode="same") * 1.6, 0, 1)
        bgm = bgm * (1.0 - args.duck * act_s)[:, None]

    # 3) 音效拟音
    sfx = np.zeros((N, 2), dtype=np.float32)
    cues = []
    if args.cues and os.path.exists(args.cues):
        raw = json.load(open(args.cues, encoding="utf-8"))
        cues = raw.get("cues", []) if isinstance(raw, dict) else raw
        sfx_dir = args.sfx_dir or os.path.dirname(os.path.abspath(args.cues))
        cache = {}
        for cu in cues:
            fn = cu["file"]
            p = fn if os.path.isabs(fn) else os.path.join(sfx_dir, fn)
            if p not in cache:
                cache[p] = read_wav(p, sr)
            a = cache[p]
            pan = float(cu.get("pan", 0.0))
            g = float(cu["gain"]) * sfx_gain
            gl = g * (1.0 - max(0.0, pan) * 0.65)
            gr = g * (1.0 - max(0.0, -pan) * 0.65)
            i0 = int(round(float(cu["t"]) * sr))
            if i0 >= N:
                continue
            n = min(len(a), N - i0)
            sfx[i0:i0 + n, 0] += a[:n, 0] * gl
            sfx[i0:i0 + n, 1] += a[:n, 1] * gr

    mix = bgm + vo + sfx
    peak = float(np.max(np.abs(mix)))
    if peak > args.ceiling:
        g = args.ceiling / peak
    else:
        g = min(args.max_boost, args.ceiling / (peak + 1e-9))
    mix *= g
    bgm *= g
    sfx *= g
    vo *= g

    save_wav(args.out, mix, sr)
    if args.stems_dir:
        save_wav(os.path.join(args.stems_dir, "bgm.wav"), bgm, sr)
        save_wav(os.path.join(args.stems_dir, "sfx.wav"), sfx, sr)
        if voiced:
            save_wav(os.path.join(args.stems_dir, "voice.wav"), vo, sr)

    print(f"mode={'voice+bgm+sfx' if voiced else 'bgm+sfx'} cues={len(cues)} final_gain={g:.3f}")
    print(f"mix peak={float(np.max(np.abs(mix))):.3f} rms={rms(mix):.4f} "
          f"bgm_rms={rms(bgm):.4f} sfx_peak={float(np.max(np.abs(sfx))):.3f}"
          + (f" vo_active_rms={rms_active(vo):.4f}" if voiced else ""))
    print("saved", os.path.abspath(args.out))


if __name__ == "__main__":
    main()