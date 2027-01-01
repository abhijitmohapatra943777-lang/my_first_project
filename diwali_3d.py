#!/usr/bin/env python3
"""
✨ DIWALI 3D VISUALISER ✨  –  renders a vertical (9:16) social-media video
=========================================================================
A fully procedural 3D scene (no assets, no GPU, no 3D engine needed):

  • giant hero diya + rotating, pulsing 3D rangoli mandala
  • 100+ flickering diyas (clay bowls + animated flames) in rings and paths
  • glowing temple with golden dome, windows and marigold torans
  • skyline with lit windows, fairy-light strings
  • rising sky lanterns (akash kandil) and floating embers
  • cinematic fireworks (peony, ring, willow, double, crackle, HEART)
    with rocket trails, flashes and a grand finale
  • fireworks particles converge into "HAPPY DIWALI" at the end
  • cinematic camera: low reveal -> pull-back -> sway -> frontal finale
  • bloom / glow, tone-mapping, vignette, film grain
  • synthesised soundtrack (tanpura drone, Bhoopali bell melody,
    dhol pulse, firework whistles / booms / crackle) – no audio files needed

Only needs:  numpy, opencv-python, Pillow, scipy  (+ ffmpeg on PATH)

    pip install numpy opencv-python pillow scipy

Usage
-----
    python diwali_3d.py                       # 1080x1920, 30 s, 30 fps  -> diwali_3d.mp4
    python diwali_3d.py --fast                # 540x960 quick preview
    python diwali_3d.py --frame 24 --out f.png   # render a single still at t=24 s
    python diwali_3d.py --text "Happy Diwali" --subtext "From the Sharma family"
    python diwali_3d.py --no-audio --duration 20 --fps 60

Tip for Instagram Reels / YouTube Shorts: keep the default 1080x1920.
The title text sits in the safe zone (not under the app buttons).
"""
import argparse
import math
import os
import shutil
import subprocess
import sys
import wave
from multiprocessing import Pool, cpu_count

import cv2
import numpy as np

# --------------------------------------------------------------------------
#  Palette
# --------------------------------------------------------------------------
GOLD = (1.00, 0.72, 0.20)
ORANGE = (1.00, 0.45, 0.08)
MAGENTA = (1.00, 0.12, 0.45)
CYAN = (0.10, 0.75, 1.00)
GREEN = (0.25, 1.00, 0.45)
VIOLET = (0.62, 0.25, 1.00)
WHITE = (1.00, 0.95, 0.85)
RED = (1.00, 0.15, 0.10)
YELLOW = (1.00, 0.88, 0.20)
RANGOLI_PAL = np.array([MAGENTA, ORANGE, YELLOW, CYAN, WHITE, GREEN, VIOLET], np.float32)
FW_PAL = [GOLD, MAGENTA, ORANGE, CYAN, GREEN, VIOLET, WHITE, RED, YELLOW]

G = {}  # global scene state (built once per process by init_scene)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def col(c, n=None):
    c = np.asarray(c, np.float32)
    return c if n is None else np.tile(c, (n, 1))


# --------------------------------------------------------------------------
#  Geometry builders (run once)
# --------------------------------------------------------------------------
def line_pts(p0, p1, step):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    n = max(2, int(np.linalg.norm(p1 - p0) / step))
    s = np.linspace(0, 1, n)[:, None]
    return (p0 + (p1 - p0) * s).astype(np.float32)


def box_edges(cx, cz, w, y0, y1, d, step=0.09):
    x0, x1, z0, z1 = cx - w / 2, cx + w / 2, cz - d / 2, cz + d / 2
    c = [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1),
         (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]
    e = [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4),
         (0, 4), (1, 5), (2, 6), (3, 7)]
    return np.concatenate([line_pts(c[a], c[b], step) for a, b in e])


def catenary(p0, p1, sag, n):
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    s = np.linspace(0, 1, n)[:, None]
    P = p0 + (p1 - p0) * s
    P[:, 1] -= sag * 4 * s[:, 0] * (1 - s[:, 0])
    return P.astype(np.float32)


def build_flame(rng, n=46):
    hn = rng.random(n) ** 0.85
    r = 0.075 * np.sin(np.pi * np.clip(hn, 0, 1) ** 0.6) * (1 - 0.3 * hn) * np.sqrt(rng.random(n))
    th = rng.random(n) * 2 * np.pi
    loc = np.stack([r * np.cos(th), hn * 0.30, r * np.sin(th)], 1).astype(np.float32)
    stops = np.array([[0.55, 0.75, 1.0], [1.0, 0.95, 0.6], [1.0, 0.55, 0.12], [1.0, 0.25, 0.05]], np.float32)
    pos = np.array([0.0, 0.18, 0.65, 1.0])
    c = np.stack([np.interp(hn, pos, stops[:, k]) for k in range(3)], 1).astype(np.float32)
    return loc, hn.astype(np.float32), c


def build_bowl(rng, n=70):
    u = rng.random(n) * 2 * np.pi
    v = np.pi / 2 + rng.random(n) * np.pi / 2
    loc = np.stack([np.sin(v) * np.cos(u) * 0.20, np.cos(v) * 0.10 + 0.0, np.sin(v) * np.sin(u) * 0.20], 1)
    rim_t = np.linspace(0, 2 * np.pi, 36, endpoint=False)
    rim = np.stack([np.cos(rim_t) * 0.20, np.zeros(36), np.sin(rim_t) * 0.20], 1)
    oil_t = rng.random(26) * 2 * np.pi
    oil_r = np.sqrt(rng.random(26)) * 0.17
    oil = np.stack([np.cos(oil_t) * oil_r, np.full(26, -0.012), np.sin(oil_t) * oil_r], 1)
    P = np.concatenate([loc, rim, oil]).astype(np.float32)
    C = np.concatenate([np.tile([0.62, 0.22, 0.07], (n, 1)),
                        np.tile([1.0, 0.62, 0.18], (36, 1)),
                        np.tile([1.0, 0.7, 0.25], (26, 1))]).astype(np.float32)
    W = np.concatenate([np.full(n, 0.55), np.full(36, 1.1), np.full(26, 0.7)]).astype(np.float32)
    return P, C, W


def make_text_points(text, subtext, font_path, sub_font_path, n_pts, rng):
    """Sample points from rendered text. Returns normalised (u in -0.5..0.5, v, line_id)."""
    from PIL import Image, ImageDraw, ImageFont

    def find_font(cands):
        for p in cands:
            if p and os.path.exists(p):
                return p
        return None

    main_font = find_font([font_path,
                           "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf",
                           "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                           "C:/Windows/Fonts/arialbd.ttf",
                           "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                           "/Library/Fonts/Arial Bold.ttf"])
    sub_font = find_font([sub_font_path, main_font])
    Wm, Hm = 1600, 700
    img = Image.new("L", (Wm, Hm), 0)
    d = ImageDraw.Draw(img)

    def fit(txt, path, max_w, start):
        size = start
        while size > 20:
            f = ImageFont.truetype(path, size) if path else ImageFont.load_default()
            bb = d.textbbox((0, 0), txt, font=f)
            if bb[2] - bb[0] <= max_w:
                return f, bb
            size -= 6
        return f, bb

    f1, b1 = fit(text, main_font, 1500, 330)
    y1 = 120
    d.text(((Wm - (b1[2] - b1[0])) / 2 - b1[0], y1 - b1[1]), text, font=f1, fill=255)
    h1_bottom = y1 + (b1[3] - b1[1])
    if subtext:
        f2, b2 = fit(subtext, sub_font, 1350, 150)
        y2 = h1_bottom + 90
        d.text(((Wm - (b2[2] - b2[0])) / 2 - b2[0], y2 - b2[1]), subtext, font=f2, fill=255)
    m = np.array(img) > 128
    ys, xs = np.nonzero(m)
    sel = rng.choice(len(xs), size=n_pts, replace=len(xs) < n_pts)
    xs, ys = xs[sel] + rng.random(n_pts), ys[sel] + rng.random(n_pts)
    u = (xs / Wm - 0.5)
    v = (ys / Hm - 0.5) * (Hm / Wm)
    # roughly centre vertically on the actual content
    v -= (ys.min() / Hm + ys.max() / Hm - 1) * 0.5 * (Hm / Wm)
    line = (ys > h1_bottom + 20).astype(np.int32)
    return u.astype(np.float32), v.astype(np.float32), line


def build_bursts(rng, T):
    bursts = []
    t = 2.0
    types = ['peony', 'ring', 'willow', 'double', 'crackle', 'peony', 'heart', 'crackle', 'double']
    i = 0
    while t < T - 1.2:
        late = t > T - 11
        typ = types[i % len(types)] if not late else rng.choice(['peony', 'double', 'crackle', 'heart', 'willow', 'ring'])
        c = np.array([rng.uniform(-11, 11), rng.uniform(8.5, 16.5), rng.uniform(-27, -12)], np.float32)
        if typ == 'heart':
            c[0] = rng.uniform(-5, 5)
        c1 = np.array(FW_PAL[rng.integers(len(FW_PAL))], np.float32)
        c2 = np.array(FW_PAL[rng.integers(len(FW_PAL))], np.float32)
        if typ == 'willow':
            c1 = np.array(GOLD, np.float32)
        if typ == 'heart':
            c1 = np.array(MAGENTA if rng.random() < .6 else RED, np.float32)
        b = make_burst(rng, typ, c, c1, c2, t)
        bursts.append(b)
        gap = rng.uniform(0.95, 1.5) if t < 8 else (rng.uniform(0.55, 0.95) if t < 16 else rng.uniform(0.30, 0.52))
        t += gap
        i += 1
    return bursts


def make_burst(rng, typ, c, c1, c2, t0):
    k, grav, glitter = 1.5, 0.9, False
    life_base = rng.uniform(2.0, 2.8)

    def sphere(n, shell=0.7):
        d = rng.normal(size=(n, 3))
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        sp = np.where(rng.random(n) < shell, 0.93 + 0.07 * rng.random(n), rng.random(n) ** 0.5)
        return d * sp[:, None]

    if typ == 'peony':
        V = rng.uniform(7.0, 8.4)
        v = sphere(540) * V
        cols = np.tile(c1, (len(v), 1))
    elif typ == 'double':
        V = rng.uniform(7.4, 8.6)
        v = np.concatenate([sphere(340, 0.9) * V, sphere(240, 0.9) * V * 0.52])
        cols = np.concatenate([np.tile(c1, (340, 1)), np.tile(c2, (240, 1))])
    elif typ == 'ring':
        V = rng.uniform(7.5, 8.5)
        a, b = rng.normal(size=3), rng.normal(size=3)
        e1 = a / np.linalg.norm(a)
        b -= e1 * (b @ e1)
        e2 = b / np.linalg.norm(b)
        ph = rng.random(300) * 2 * np.pi
        ring = (np.cos(ph)[:, None] * e1 + np.sin(ph)[:, None] * e2) * V
        v = np.concatenate([ring, sphere(120, 0.2) * V * 0.35])
        cols = np.concatenate([np.tile(c1, (300, 1)), np.tile(c2, (120, 1))])
    elif typ == 'willow':
        V = rng.uniform(6.0, 7.2)
        v = sphere(430, 0.85) * V
        cols = np.tile(c1, (len(v), 1))
        k, grav, glitter, life_base = 1.25, 2.3, True, rng.uniform(3.2, 3.9)
    elif typ == 'crackle':
        V = rng.uniform(7.0, 8.2)
        v = sphere(460, 0.8) * V
        cols = np.tile(c1, (len(v), 1))
        glitter = True
    else:  # heart (lies in a plane facing the camera)
        th = rng.random(380) * 2 * np.pi
        hx = 16 * np.sin(th) ** 3
        hy = 13 * np.cos(th) - 5 * np.cos(2 * th) - 2 * np.cos(3 * th) - np.cos(4 * th)
        sc = 0.46
        v = np.stack([hx * sc, hy * sc + 0.4, rng.normal(size=380) * 0.15], 1)
        cols = np.tile(c1, (len(v), 1))
        grav = 0.25
    n = len(v)
    L = life_base * (0.82 + 0.35 * rng.random(n))
    cols = cols * (0.85 + 0.3 * rng.random((n, 1)))
    return dict(t0=t0, c=c, type=typ, v=v.astype(np.float32), L=L.astype(np.float32),
                col=cols.astype(np.float32), k=k, grav=grav, glitter=glitter,
                ph=(rng.random(n) * 60).astype(np.float32), Lmax=float(L.max()),
                asc=0.85, c1=c1, launch=np.array([c[0] * 0.75, 0.0, c[2]], np.float32),
                seed=int(rng.integers(1 << 30)))


# --------------------------------------------------------------------------
#  Scene init
# --------------------------------------------------------------------------
def init_scene(W, H, FPS, T, text, subtext, font, sub_font):
    G.update(W=W, H=H, FPS=FPS, T=T, S=W / 1080.0)
    rng = np.random.default_rng(2026)

    # ---- stars
    n = 1100
    d = rng.normal(size=(n, 3))
    d[:, 1] = np.abs(d[:, 1]) * 0.9 + 0.05
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    sc = np.stack([np.interp(rng.random(n), [0, .5, 1], [a, b, c]) for a, b, c in
                   zip((0.7, 0.8, 1.0), (0.85, 0.9, 0.95), (1.0, 1.0, 0.8))], 1)
    G['stars'] = dict(P=(d * 95).astype(np.float32), C=sc.astype(np.float32),
                      w=(0.5 + rng.random(n) * 1.6).astype(np.float32),
                      rate=(1.5 + rng.random(n) * 3).astype(np.float32),
                      ph=(rng.random(n) * 6.28).astype(np.float32))

    # ---- skyline buildings (+ windows, rim light, roof string lights)
    edge_P, edge_W, win_P, win_C, win_ph, bulb_P, bulb_C, bulb_ph = [], [], [], [], [], [], [], []
    x = -34.0
    while x < 34:
        w = rng.uniform(2.2, 4.6)
        cx = x + w / 2
        x += w + rng.uniform(0.0, 0.5)
        if abs(cx) < 6.2:
            continue
        h = rng.uniform(3.5, 9.5) * (1.0 if abs(cx) > 12 else 0.75)
        z = rng.uniform(-24, -18)
        dd = rng.uniform(2.5, 4.0)
        e = box_edges(cx, z, w, 0, h, dd, 0.12)
        edge_P.append(e)
        edge_W.append(np.full(len(e), 0.22, np.float32))
        zf = z + dd / 2
        cols_n, rows_n = max(1, int(w / 0.75)), max(1, int((h - 0.6) / 0.95))
        for i in range(cols_n):
            for j in range(rows_n):
                if rng.random() < 0.58:
                    wx = cx - w / 2 + (i + 0.5) * w / cols_n
                    wy = 0.7 + (j + 0.5) * (h - 0.9) / rows_n
                    for ox in (-0.07, 0.07):
                        for oy in (-0.09, 0.09):
                            win_P.append((wx + ox, wy + oy, zf + 0.01))
                            win_C.append(np.array((1.0, 0.65 + 0.2 * rng.random(), 0.25 + 0.2 * rng.random())) *
                                         (0.5 + 0.5 * rng.random()))
                            win_ph.append(rng.random() * 6.28)
        roof = line_pts((cx - w / 2, h, zf), (cx + w / 2, h, zf), 0.33)
        for i, p in enumerate(roof):
            bulb_P.append(p)
            bulb_C.append(RANGOLI_PAL[(i + len(bulb_P)) % len(RANGOLI_PAL)])
            bulb_ph.append(rng.random() * 6.28)
    G['sky_edges'] = (np.concatenate(edge_P), np.concatenate(edge_W))
    G['win'] = (np.array(win_P, np.float32), np.array(win_C, np.float32), np.array(win_ph, np.float32))
    G['bulbs_sky'] = (np.array(bulb_P, np.float32), np.array(bulb_C, np.float32), np.array(bulb_ph, np.float32))

    # ---- temple
    tz = -17.0
    tiers = [(8.0, 0.0, 3.2), (6.6, 3.2, 5.0), (5.2, 5.0, 6.5), (3.9, 6.5, 7.7), (2.7, 7.7, 8.6)]
    tp, tw = [], []
    for wd, y0, y1 in tiers:
        e = box_edges(0, tz, wd, y0, y1, wd * 0.55, 0.07)
        tp.append(e)
        tw.append(np.full(len(e), 0.95, np.float32))
    # dome
    th = np.linspace(0, 2 * np.pi, 160)
    ph = np.linspace(0, np.pi / 2, 18)
    dome = []
    for p in ph:                                   # latitude rings
        r = 1.35 * math.cos(p)
        yy = 8.6 + 1.35 * math.sin(p)
        dome.append(np.stack([r * np.cos(th), np.full_like(th, yy), tz + r * np.sin(th)], 1))
    for a in np.linspace(0, 2 * np.pi, 16, endpoint=False):  # meridians
        pp = np.linspace(0, np.pi / 2, 40)
        dome.append(np.stack([1.35 * np.cos(pp) * math.cos(a), 8.6 + 1.35 * np.sin(pp),
                              tz + 1.35 * np.cos(pp) * math.sin(a)], 1))
    kalash = np.stack([np.zeros(40), np.linspace(9.95, 11.0, 40), np.full(40, tz)], 1)
    dome.append(kalash)
    ball = rng.normal(size=(60, 3))
    ball = ball / np.linalg.norm(ball, axis=1, keepdims=True) * 0.12 + [0, 11.1, tz]
    dome.append(ball)
    dm = np.concatenate(dome).astype(np.float32)
    tp.append(dm)
    tw.append(np.full(len(dm), 1.1, np.float32))
    # arched door
    ang = np.linspace(0, np.pi, 70)
    door = np.concatenate([np.stack([1.0 * np.cos(ang), 1.6 + 1.0 * np.sin(ang), np.full_like(ang, tz + 2.2)], 1),
                           line_pts((-1, 0, tz + 2.2), (-1, 1.6, tz + 2.2), 0.05),
                           line_pts((1, 0, tz + 2.2), (1, 1.6, tz + 2.2), 0.05)]).astype(np.float32)
    tp.append(door)
    tw.append(np.full(len(door), 1.3, np.float32))
    # door glow fill
    gx = rng.uniform(-0.95, 0.95, 500)
    gy = rng.uniform(0, 2.55, 500)
    keep = (gy < 1.6) | ((gx ** 2 + (gy - 1.6) ** 2) < 0.95)
    G['door_fill'] = np.stack([gx[keep], gy[keep], np.full(keep.sum(), tz + 2.19)], 1).astype(np.float32)
    # pillars
    for px in (-3.4, -2.3, 2.3, 3.4):
        pl = line_pts((px, 0, tz + 2.2), (px, 3.2, tz + 2.2), 0.06)
        tp.append(pl)
        tw.append(np.full(len(pl), 0.8, np.float32))
    G['temple'] = (np.concatenate(tp), np.concatenate(tw))
    G['tz'] = tz
    # marigold torans scallops
    tor = []
    xs = np.linspace(-3.9, 3.9, 9)
    for a, b in zip(xs[:-1], xs[1:]):
        tor.append(catenary((a, 3.2, tz + 2.25), (b, 3.2, tz + 2.25), 0.5, 36))
    for a, b in zip(np.linspace(-3.0, 3.0, 7)[:-1], np.linspace(-3.0, 3.0, 7)[1:]):
        tor.append(catenary((a, 5.0, tz + 1.5), (b, 5.0, tz + 1.5), 0.4, 30))
    tor = np.concatenate(tor)
    G['toran'] = (tor, np.where(rng.random(len(tor))[:, None] < 0.55, col(ORANGE), col(YELLOW)).astype(np.float32),
                  rng.random(len(tor)).astype(np.float32) * 6.28)
    # temple windows
    tw_p = []
    for yy, wd in ((4.1, 5.8), (5.75, 4.4)):
        for xx in np.linspace(-wd / 2 + 0.6, wd / 2 - 0.6, 5):
            for ox in (-0.06, 0.06):
                for oy in (-0.12, 0.12):
                    tw_p.append((xx + ox, yy + oy, tz + 1.8))
    G['temple_win'] = np.array(tw_p, np.float32)

    # ---- fairy light strings across the scene
    strings = []
    for (p0, p1, sag) in (((-12, 6.6, -9), (12, 6.6, -9), 1.4), ((-9, 5.4, -4), (9, 5.4, -4), 1.1),
                          ((-14, 7.5, -13), (14, 7.5, -13), 1.8)):
        strings.append(catenary(p0, p1, sag, 46))
    sp = np.concatenate(strings)
    G['strings'] = (sp, np.array([RANGOLI_PAL[i % len(RANGOLI_PAL)] for i in range(len(sp))], np.float32),
                    (np.arange(len(sp)) * 0.45).astype(np.float32))
    wires = np.concatenate([catenary(p0, p1, sag, 260) for (p0, p1, sag) in
                            (((-12, 6.6, -9), (12, 6.6, -9), 1.4), ((-9, 5.4, -4), (9, 5.4, -4), 1.1),
                             ((-14, 7.5, -13), (14, 7.5, -13), 1.8))])
    G['wires'] = wires

    # ---- rangoli (polar, animated)
    rr, th0, rcol, rw, rom = [], [], [], [], []
    for i in range(18):
        Rr = 0.55 + i * 0.185
        npet = 6 + 2 * (i % 5) + (i // 6) * 2
        amp = 0.10 + 0.045 * (i % 3) + 0.01 * i
        t_ = np.linspace(0, 2 * np.pi, int(1500 + 160 * i), endpoint=False)
        r_ = Rr + amp * np.cos(npet * t_)
        idx = (i + np.floor(npet * t_ / (2 * np.pi)).astype(int)) % len(RANGOLI_PAL)
        rr.append(r_)
        th0.append(t_)
        rcol.append(RANGOLI_PAL[idx])
        rw.append(np.full(len(t_), 0.20 + 0.01 * (i % 4), np.float32))
        rom.append(np.full(len(t_), (0.14 if i % 2 else -0.11) * (1 + 0.05 * i), np.float32))
    # outer dotted border + petals ring
    for i, (Rr, nd) in enumerate(((3.55, 140), (3.78, 170), (4.02, 200))):
        t_ = np.linspace(0, 2 * np.pi, nd, endpoint=False)
        rr.append(np.full(nd, Rr))
        th0.append(t_)
        rcol.append(np.tile(RANGOLI_PAL[(i * 2 + 1) % 7], (nd, 1)))
        rw.append(np.full(nd, 1.4, np.float32))
        rom.append(np.full(nd, 0.05 * (1 if i % 2 else -1), np.float32))
    G['rg'] = (np.concatenate(rr).astype(np.float32), np.concatenate(th0).astype(np.float32),
               np.concatenate(rcol).astype(np.float32), np.concatenate(rw).astype(np.float32),
               np.concatenate(rom).astype(np.float32))

    # ---- diyas
    pos = [(0.0, 0.0, 0.0, 2.3)]
    for k in range(26):
        a = 2 * np.pi * k / 26
        pos.append((4.55 * math.cos(a), 0, 4.55 * math.sin(a), 1.0))
    for k in range(40):
        a = 2 * np.pi * (k + 0.5) / 40
        pos.append((6.3 * math.cos(a), 0, 6.3 * math.sin(a), 1.0))
    for j in range(9):
        for sx in (-1, 1):
            pos.append((sx * 2.3, 0, -5.2 - j * 1.35, 0.9))
    for sx in (-1, 1):
        for j in range(5):
            pos.append((sx * (2.8 + j * 0.9), 0, -14.5 + j * 0.0, 0.9))
    pos = np.array(pos, np.float32)
    G['diya_pos'] = pos[:, :3]
    G['diya_scale'] = pos[:, 3]
    G['diya_ph'] = (rng.random(len(pos)) * 6.28).astype(np.float32)
    G['bowl'] = build_bowl(rng)
    G['flame'] = build_flame(rng)

    # ---- lanterns
    nl = 22
    cyl_th = rng.random((nl, 160)) * 2 * np.pi
    cyl_h = rng.random((nl, 160)) * 0.46
    G['lan'] = dict(x=rng.uniform(-10, 10, nl), z=rng.uniform(-11, 7, nl), y0=rng.uniform(0, 22, nl),
                    sp=rng.uniform(0.45, 0.85, nl), ph=rng.random(nl) * 6.28, th=cyl_th, hh=cyl_h,
                    sc=rng.uniform(0.8, 1.4, nl))
    # ---- embers
    ne = 260
    G['emb'] = dict(x=rng.uniform(-6.5, 6.5, ne), z=rng.uniform(-8, 6.5, ne), y0=rng.uniform(0, 7, ne),
                    sp=rng.uniform(0.25, 0.7, ne), ph=rng.random(ne) * 6.28)

    # ---- fireworks + finale text
    G['bursts'] = build_bursts(np.random.default_rng(99), T)
    n_txt = 9500
    u, v, line = make_text_points(text, subtext, font, sub_font, n_txt, rng)
    ang = rng.random(n_txt) * 2 * np.pi
    G['txt'] = dict(u=u, v=v, line=line,
                    start=np.stack([np.cos(ang) * rng.uniform(3, 14, n_txt),
                                    rng.uniform(-3, 10, n_txt), rng.normal(size=n_txt) * 5], 1).astype(np.float32),
                    delay=rng.random(n_txt).astype(np.float32) * 1.8,
                    ph=(rng.random(n_txt) * 6.28).astype(np.float32),
                    tcol=np.stack([np.interp(rng.random(n_txt), [0, 1], [1.0, 1.0]),
                                   np.interp(rng.random(n_txt), [0, 1], [0.62, 0.9]),
                                   np.interp(rng.random(n_txt), [0, 1], [0.15, 0.45])], 1).astype(np.float32))
    G['sub_lines'] = bool(subtext)
    G['noise'] = np.random.default_rng(5)


# --------------------------------------------------------------------------
#  Camera
# --------------------------------------------------------------------------
def camera(t):
    T = G['T']
    wend = smooth(T - 10, T - 5, t)
    ang = 0.50 * math.sin(t * 0.22 + 0.6) * (1 - wend)
    k = smooth(0, 14, t)
    R = 7.5 + 5.0 * k + 0.8 * wend
    h = 0.9 + 2.6 * k + 1.0 * wend
    pos = np.array([R * math.sin(ang), h, R * math.cos(ang)])
    ty = 1.2 + 4.3 * smooth(0.5, 9, t) + 1.7 * wend
    tgt = np.array([0.6 * math.sin(t * 0.13) * (1 - wend), ty, -2.0])
    f = tgt - pos
    f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return pos, f, r, u


def project(P, V):
    pos, f, r, u = V
    W, H = G['W'], G['H']
    focal = 0.5 * H / math.tan(math.radians(33))
    d = P - pos
    z = d @ f
    x = d @ r
    y = d @ u
    z_safe = np.maximum(z, 0.05)
    return W * 0.5 + focal * x / z_safe, H * 0.5 - focal * y / z_safe, z


# --------------------------------------------------------------------------
#  Splatting
# --------------------------------------------------------------------------
class Layer:
    def __init__(self):
        self.P, self.C, self.W = [], [], []

    def add(self, P, C, w):
        P = np.asarray(P, np.float32)
        if len(P) == 0:
            return
        C = np.asarray(C, np.float32)
        if C.ndim == 1:
            C = np.tile(C, (len(P), 1))
        w = np.asarray(w, np.float32)
        if w.ndim == 0:
            w = np.full(len(P), w, np.float32)
        self.P.append(P)
        self.C.append(C)
        self.W.append(w)

    def cat(self):
        if not self.P:
            return None
        return np.concatenate(self.P), np.concatenate(self.C), np.concatenate(self.W)


def splat(layer, V, Wb, Hb, scale, atten=True, exp=0.7):
    out = np.zeros((Hb * Wb, 3), np.float32)
    dat = layer.cat()
    if dat is None:
        return out.reshape(Hb, Wb, 3)
    P, C, w = dat
    sx, sy, z = project(P, V)
    sx, sy = sx * scale, sy * scale
    if atten:
        w = w * np.clip((12.0 / np.maximum(z, 0.1)) ** exp, 0.25, 2.2)
    m = (z > 0.4) & (sx >= 0) & (sx < Wb - 1) & (sy >= 0) & (sy < Hb - 1) & (w > 1e-4)
    sx, sy, C, w = sx[m], sy[m], C[m], w[m]
    if len(sx) == 0:
        return out.reshape(Hb, Wb, 3)
    x0 = sx.astype(np.int32)
    y0 = sy.astype(np.int32)
    fx = (sx - x0).astype(np.float32)
    fy = (sy - y0).astype(np.float32)
    base = y0 * Wb + x0
    idx = np.concatenate([base, base + 1, base + Wb, base + Wb + 1])
    wt = np.concatenate([(1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy]) * np.tile(w, 4)
    vals = np.tile(C, (4, 1)) * wt[:, None]
    order = np.argsort(idx, kind='stable')
    idx, vals = idx[order], vals[order]
    uniq, start = np.unique(idx, return_index=True)
    out[uniq] += np.add.reduceat(vals, start, axis=0)
    return out.reshape(Hb, Wb, 3)


# --------------------------------------------------------------------------
#  Scene content for one instant
# --------------------------------------------------------------------------
def fill_scene(t, pts, soft, hs, hl):
    T = G['T']
    # --- stars
    s = G['stars']
    tw = 0.55 + 0.45 * np.sin(t * s['rate'] + s['ph'])
    pts.add(s['P'], s['C'], s['w'] * tw * 9.0)

    # --- skyline
    e, ew = G['sky_edges']
    pts.add(e, col((0.25, 0.35, 0.9)), ew * 2.0)
    P, C, ph = G['win']
    fl = 0.8 + 0.2 * np.sin(t * 1.3 + ph * 3)
    soft.add(P, C, fl * 0.55)
    P, C, ph = G['bulbs_sky']
    tw = 0.5 + 0.5 * np.sin(t * 3.0 + ph)
    soft.add(P, C, 0.7 * tw + 0.2)

    # --- temple
    P, w = G['temple']
    flick = 0.9 + 0.1 * math.sin(t * 2.0)
    pts.add(P, col(GOLD), w * 3.2 * flick)
    soft.add(G['door_fill'], col((1.0, 0.7, 0.28)), 0.9 + 0.2 * math.sin(t * 7))
    soft.add(G['temple_win'], col((1.0, 0.75, 0.35)), 0.8)
    tor, tc, tph = G['toran']
    soft.add(tor, tc, 0.9 + 0.25 * np.sin(t * 2.5 + tph))
    tz = G['tz']
    hl.add([(0, 4.5, tz + 2.5)], col((1.0, 0.55, 0.2)), 1.1 + 0.1 * math.sin(t * 1.7))
    hl.add([(0, 10.0, tz)], col((1.0, 0.7, 0.3)), 0.8)
    hs.add([(0, 1.0, tz + 3)], col((1.0, 0.65, 0.25)), 1.2)

    # --- fairy lights
    P, C, ph = G['strings']
    chase = 0.5 + 0.5 * np.sin(t * 4.0 - ph)
    soft.add(P, C, 1.1 * chase + 0.35)
    hs.add(P, C, 0.18 * chase + 0.04)
    pts.add(G['wires'], col((0.35, 0.28, 0.2)), 0.18)

    # --- rangoli
    r, th0, rc, rw, om = G['rg']
    th = th0 + om * t
    ripple = 0.62 + 0.38 * np.sin(3.2 * t - 2.4 * r)
    breath = 1.0 + 0.06 * math.sin(t * 1.5)
    P = np.stack([r * np.cos(th) * breath, np.full_like(r, 0.015), r * np.sin(th) * breath], 1)
    pts.add(P, rc, rw * ripple * 1.2)
    soft.add(P, rc, rw * ripple * 0.85)
    # soft rangoli glow on ground
    hl.add([(0, 0.05, 0)], col((1.0, 0.45, 0.25)), 0.55)

    # --- diyas
    dp, ds, dph = G['diya_pos'], G['diya_scale'], G['diya_ph']
    bP, bC, bW = G['bowl']
    ND = len(dp)
    allbowl = (bP[None] * ds[:, None, None] + dp[:, None]).reshape(-1, 3)
    pts.add(allbowl, np.tile(bC, (ND, 1)), np.tile(bW, ND) * 0.9)
    fl_loc, fl_hn, fl_c = G['flame']
    flick = 1.0 + 0.10 * np.sin(t * 9 + dph) + 0.06 * np.sin(t * 17 + dph * 2.3)
    sway = (0.035 * np.sin(t * 7 + dph) + 0.02 * np.sin(t * 13 + 2 * dph))
    nf = len(fl_loc)
    loc = fl_loc[None] * np.array([1, 1, 1], np.float32)
    loc = loc * np.stack([np.ones_like(flick), flick, np.ones_like(flick)], 1)[:, None, :]
    swx = sway[:, None] * (fl_hn[None] ** 2)
    swz = 0.6 * sway[:, None] * (fl_hn[None] ** 2) * np.cos(dph[:, None] * 3)
    FP = loc * ds[:, None, None]
    FP[..., 0] += swx * ds[:, None]
    FP[..., 2] += swz * ds[:, None]
    FP += (dp + np.array([0, 0.045, 0], np.float32) * ds[:, None])[:, None]
    soft.add(FP.reshape(-1, 3), np.tile(fl_c, (ND, 1)), np.tile(0.9 * (1.15 - 0.4 * fl_hn), ND) * np.repeat(flick, nf))
    hs.add(dp + np.array([0, 0.18, 0], np.float32) * ds[:, None], col((1.0, 0.55, 0.15)), 0.75 * flick * np.maximum(ds, 1) ** 0.5)
    hl.add(dp + np.array([0, 0.3, 0], np.float32), col((1.0, 0.45, 0.1)), 0.33 * flick * ds ** 0.7)

    # --- lanterns
    L = G['lan']
    y = (L['y0'] + L['sp'] * t) % 24.0
    x = L['x'] + 0.6 * np.sin(t * 0.35 + L['ph']) + 0.15 * y * np.sin(L['ph'])
    z = L['z'] + 0.5 * np.cos(t * 0.3 + L['ph'])
    top = y > 0
    rad = 0.16 + 0.07 * (L['hh'] / 0.46)
    rad = rad * L['sc'][:, None]
    cx = x[:, None] + rad * np.cos(L['th'])
    cz = z[:, None] + rad * np.sin(L['th'])
    cy = y[:, None] + L['hh'] * L['sc'][:, None]
    CP = np.stack([cx, cy, cz], -1).reshape(-1, 3)
    fade = (smooth(0, 1.5, y) * (1 - smooth(18, 23, y)))[:, None] * np.ones((1, 160))
    flick = (0.9 + 0.1 * np.sin(t * 5 + L['ph']))[:, None]
    soft.add(CP, col((1.0, 0.42, 0.08)), (fade * flick * 0.5).reshape(-1))
    core = np.stack([x, y + 0.22 * L['sc'], z], 1)
    hs.add(core, col((1.0, 0.5, 0.12)), 1.0 * fade[:, 0] * flick[:, 0])
    hl.add(core, col((1.0, 0.4, 0.1)), 0.28 * fade[:, 0])
    pts.add(core, col((1.0, 0.85, 0.5)), 1.4 * fade[:, 0])

    # --- embers
    E = G['emb']
    ey = (E['y0'] + E['sp'] * t) % 7.5
    ex = E['x'] + 0.35 * np.sin(t * 0.9 + E['ph'] + ey)
    ez = E['z'] + 0.35 * np.cos(t * 0.8 + E['ph'] * 2 + ey)
    ef = smooth(0, 0.6, ey) * (1 - smooth(5.0, 7.5, ey))
    soft.add(np.stack([ex, ey + 0.2, ez], 1), col((1.0, 0.6, 0.15)), ef * (0.5 + 0.5 * np.sin(t * 6 + E['ph'])) * 0.8)

    # --- fireworks
    fireworks(t, soft, hs, hl, pts)

    # --- finale text
    text_points(t, soft, pts, hs)


def fireworks(t, soft, hs, hl, pts):
    for bi, b in enumerate(G['bursts']):
        a0 = t - b['t0']
        # rocket
        if -b['asc'] <= a0 <= 0.05:
            rr = np.random.default_rng(b['seed'] + int(t * 30))
            K = 16
            tj = t - np.arange(K) * 0.028
            p = (tj - (b['t0'] - b['asc'])) / b['asc']
            ok = (p >= 0) & (p <= 1)
            if ok.any():
                p = p[ok]
                e = 1 - (1 - p) ** 2
                pos = b['launch'][None] + (b['c'] - b['launch'])[None] * e[:, None]
                pos = pos + rr.normal(size=pos.shape) * 0.05 * (np.arange(len(p))[:, None] * 0.25 + 0.2)
                wgt = 1.4 * 0.80 ** np.arange(ok.sum())
                soft.add(pos, col((1.0, 0.82, 0.45)), wgt)
                hs.add(pos[:1], col((1.0, 0.7, 0.35)), 0.8)
        if a0 < 0 or a0 > b['Lmax'] + 0.05:
            continue
        # flash
        hl.add([b['c']], b['c1'], 1.1 * math.exp(-a0 * 4.0) + 0.35 * max(0, 1 - a0 / b['Lmax']) ** 2)
        hs.add([b['c']], b['c1'], 0.8 * math.exp(-a0 * 7.0))
        # particles with motion trails
        K, tau = 9, 0.021
        A = (a0 - np.arange(K) * tau)[None, :]
        k = b['k']
        disp = (1 - np.exp(-k * A)) / k
        pos = b['c'][None, None] + b['v'][:, None, :] * disp[..., None]
        pos[..., 1] -= 0.5 * b['grav'] * A ** 2
        life = b['L'][:, None]
        frac = A / life
        valid = (A > 0) & (frac < 1)
        br = np.clip(1 - frac, 0, 1) ** 1.35 * (0.78 ** np.arange(K))[None, :]
        if b['glitter']:
            gl = np.sin(A * 48 + b['ph'][:, None]) > 0.1
            br = np.where(frac > 0.42, br * np.where(gl, 1.6, 0.12), br)
        br = br * (1 + 3.0 * max(0.0, 1 - a0 / 0.12))
        cc = b['col'][:, None, :] * (1 - 0.45 * frac[..., None]) + np.array([1.0, 0.35, 0.08]) * 0.45 * frac[..., None]
        m = valid
        soft.add(pos[m], cc[m], (br[m] * 1.9))
        pts.add(pos[m][::3], cc[m][::3], br[m][::3] * 1.2)


def text_points(t, soft, pts, hs):
    T = G['T']
    t_start = T - 10.0
    if t < t_start:
        return
    X = G['txt']
    p = np.clip((t - t_start - X['delay']) / 3.3, 0, 1)
    e = p * p * (3 - 2 * p)
    Wt = 6.3
    cx_, cy_, cz_ = 0.0, 8.5, 1.0
    tgt = np.stack([cx_ + X['u'] * Wt, cy_ - X['v'] * Wt + (X['line'] * -0.0), np.full_like(X['u'], cz_)], 1)
    tgt[:, 1] += 0.15 * np.sin(t * 1.7 + X['ph']) * 0.0
    pos = X['start'] * (1 - e)[:, None] + tgt * e[:, None]
    sw = np.sin(np.pi * p)
    pos[:, 0] += sw * 1.6 * np.sin(X['ph'] * 3 + t * 2)
    pos[:, 1] += sw * 1.6 * np.cos(X['ph'] * 2 + t * 2.3)
    pos += (1 - e)[:, None] * 0 + e[:, None] * 0.012 * np.stack([np.sin(t * 3 + X['ph'] * 5), np.cos(t * 2.6 + X['ph'] * 3), 0 * X['ph']], 1)
    # colour: white-hot while flying, gold when settled
    cc = X['tcol'] * e[:, None] + np.array(WHITE, np.float32)[None] * (1 - e[:, None])
    tw = 0.6 + 0.4 * np.sin(t * 3.2 + X['ph'] * 4)
    sweep_x = (-4.0 + ((t * 2.2) % 12.0))
    sweepw = 1 + 2.4 * np.exp(-((pos[:, 0] - sweep_x) / 0.45) ** 2) * e
    vis = smooth(0, 0.15, p)
    wgt = (0.85 * tw * sweepw * vis * (0.6 + 0.9 * (1 - e) + 0.4))
    soft.add(pos, cc, wgt)
    pts.add(pos, cc, wgt * 0.5)
    if e.mean() > 0.6:
        hs.add(np.array([[0, cy_, cz_]]) + np.array([[-1.8, 0, 0], [0, 0, 0], [1.8, 0, 0]]), col((1.0, 0.65, 0.2)), 0.35 * float(e.mean()))


# --------------------------------------------------------------------------
#  Compositing
# --------------------------------------------------------------------------
def background(V, t):
    W, H = G['W'], G['H']
    pos, f, r, u = V
    focal = 0.5 * H / math.tan(math.radians(33))
    tan_pitch = f[1] / math.sqrt(max(1e-6, 1 - f[1] ** 2))
    hor = H / 2 + focal * tan_pitch
    e = ((hor - np.arange(H, dtype=np.float32)) / focal)[:, None]
    up = np.clip(e, 0, None)
    top = np.array([0.006, 0.006, 0.035], np.float32)
    mid = np.array([0.045, 0.018, 0.085], np.float32)
    glow = np.array([0.34, 0.10, 0.05], np.float32)
    k = smooth(0, 1.3, up)[..., None]
    sky = mid * (1 - k) + top * k
    sky = sky + glow * np.exp(-up / 0.10)[..., None] * 0.55 + np.array([0.02, 0.008, 0.02], np.float32)
    below = (e < 0)[..., None]
    ground = np.array([0.012, 0.007, 0.010], np.float32) + (mid + glow * 0.55 + 0.02) * np.exp(e / 0.06)[..., None]
    img = np.where(below, ground, sky)
    return np.broadcast_to(img, (H, W, 3)).astype(np.float32)


def blur_small(img, sig):
    return cv2.GaussianBlur(img, (0, 0), sig)


def render_frame(t):
    W, H, S = G['W'], G['H'], G['S']
    V = camera(t)
    pts, soft, hs, hl = Layer(), Layer(), Layer(), Layer()
    fill_scene(t, pts, soft, hs, hl)
    Ph = splat(pts, V, W, H, 1.0)
    So = splat(soft, V, W, H, 1.0)
    Wq, Hq = W // 4, H // 4
    Hs = splat(hs, V, Wq, Hq, 0.25, exp=0.6)
    Hl = splat(hl, V, Wq, Hq, 0.25, exp=0.6)

    s1 = 0.85 * S
    base = cv2.GaussianBlur(Ph, (0, 0), s1) * (2 * math.pi * s1 * s1) * 0.55
    s2 = 2.3 * S
    base += cv2.GaussianBlur(So, (0, 0), s2) * (2 * math.pi * s2 * s2) * 0.80

    small = cv2.resize(base, (Wq, Hq), interpolation=cv2.INTER_AREA)
    bloom = 0.55 * blur_small(small, 1.6 * S) + 0.50 * blur_small(small, 5.0 * S) + 0.45 * blur_small(small, 16 * S)
    sg = 4.0 * S
    sgl = 15.0 * S
    halos = (cv2.GaussianBlur(Hs, (0, 0), sg) * (2 * math.pi * sg * sg) * 0.40 +
             cv2.GaussianBlur(Hl, (0, 0), sgl) * (2 * math.pi * sgl * sgl) * 0.55)
    glow = cv2.resize(bloom + halos, (W, H), interpolation=cv2.INTER_LINEAR)

    img = background(V, t) + base + glow
    # tone map (filmic-ish) + warm grade
    img = 1.0 - np.exp(-img * 1.25)
    img = np.power(np.clip(img, 0, 1), 0.92)
    # vignette
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rr = ((xx / W - 0.5) ** 2 * 1.0 + (yy / H - 0.5) ** 2 * 0.55)
    img *= (1.0 - 1.15 * rr)[..., None]
    # fades
    T = G['T']
    fade = smooth(0, 1.8, t) * (1 - smooth(T - 1.0, T, t))
    img *= fade
    # grain / dither
    g = np.random.default_rng(int(t * 1000) % (2 ** 31)).normal(0, 0.007, (H, W, 1)).astype(np.float32)
    img = np.clip(img + g, 0, 1)
    out = (img[..., ::-1] * 255 + 0.5).astype(np.uint8)  # RGB -> BGR for OpenCV / ffmpeg
    return out


# --------------------------------------------------------------------------
#  Audio synthesis
# --------------------------------------------------------------------------
def synth_audio(path, T, bursts, sr=44100):
    from scipy.signal import fftconvolve
    n = int(T * sr)
    Lc, Rc = np.zeros(n, np.float32), np.zeros(n, np.float32)
    rng = np.random.default_rng(11)

    def add(sig, start, pan=0.5, gain=1.0):
        i = int(start * sr)
        if i >= n or i < 0:
            if i < 0:
                sig = sig[-i:]
                i = 0
            else:
                return
        j = min(n, i + len(sig))
        s = sig[:j - i] * gain
        Lc[i:j] += s * math.sqrt(1 - pan)
        Rc[i:j] += s * math.sqrt(pan)

    # tanpura drone  (Pa Sa Sa Sa-low)
    Sa = 130.81
    pat = [Sa * 1.5, Sa * 2, Sa * 2, Sa]
    tt = np.arange(int(5.0 * sr)) / sr
    for i, k in enumerate(np.arange(0.2, T, 1.55)):
        f = pat[i % 4]
        sig = np.zeros_like(tt)
        for h in range(1, 14):
            sig += np.exp(-((h - 5) / 4.5) ** 2) / h ** 0.6 * np.sin(2 * np.pi * f * h * tt * (1 + 0.0004 * rng.normal()))
        add((sig * np.exp(-tt / 2.6) * (1 - np.exp(-tt * 60))).astype(np.float32), k, 0.5 + 0.12 * math.sin(i), 0.045)
    # bell melody in raga Bhoopali  (C D E G A C)
    scale = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5]
    tb = np.arange(int(2.6 * sr)) / sr
    idx = 2
    step = 0.375
    for i, k in enumerate(np.arange(1.0, T - 1.0, step)):
        if rng.random() < 0.22 and k > 3:
            continue
        idx = int(np.clip(idx + rng.choice([-2, -1, -1, 0, 1, 1, 2]), 0, 5))
        f = scale[idx]
        env = np.exp(-tb / 0.9)
        sig = np.sin(2 * np.pi * f * tb + 2.2 * env * np.sin(2 * np.pi * 2.0 * f * tb)) * env
        sig += 0.3 * np.sin(2 * np.pi * f * 3.01 * tb) * np.exp(-tb / 0.25)
        lvl = 0.05 + 0.04 * smooth(0, 10, k)
        add(sig.astype(np.float32), k, rng.uniform(0.2, 0.8), lvl)
    # dhol-ish pulse from 8 s
    tk = np.arange(int(0.35 * sr)) / sr
    kick = (np.sin(2 * np.pi * (48 + 70 * np.exp(-tk * 22)) * tk) * np.exp(-tk / 0.11)).astype(np.float32)
    hat_n = rng.normal(size=int(0.05 * sr)).astype(np.float32)
    hat = np.diff(hat_n, prepend=0) * np.exp(-np.arange(len(hat_n)) / (0.012 * sr))
    for k in np.arange(8.0, T - 0.5, 0.5):
        add(kick, k, 0.5, 0.40 * smooth(8, 14, k))
        add(hat, k + 0.25, 0.65, 0.20 * smooth(8, 14, k))
        if (k - 8) % 2 == 1.5 or True:
            add(hat, k + 0.375, 0.4, 0.09 * smooth(8, 14, k))
    # fireworks: whistle + boom + crackle
    for b in bursts:
        t0 = b['t0']
        tw_ = np.arange(int(b['asc'] * sr)) / sr
        fr = 500 * (4.2 ** (tw_ / b['asc']))
        wh = np.sin(2 * np.pi * np.cumsum(fr) / sr) * (tw_ / b['asc']) ** 0.5 * 0.6
        add(wh.astype(np.float32), t0 - b['asc'], 0.5 + (b['c'][0] / 40), 0.035)
        tb_ = np.arange(int(1.6 * sr)) / sr
        noise = rng.normal(size=len(tb_))
        lp = np.convolve(noise, np.ones(40) / 40, mode='same') * 3.0
        boom = (np.sin(2 * np.pi * (36 + 60 * np.exp(-tb_ * 9)) * tb_) * 1.0 + lp * 0.8) * np.exp(-tb_ / 0.33)
        dist = 0.55 + 0.45 * (1 - (b['c'][2] + 27) / 15)
        add(boom.astype(np.float32), t0, 0.5 + (b['c'][0] / 40), 0.55 * dist)
        tc = np.zeros(int(2.0 * sr), np.float32)
        nclk = 110 if b['glitter'] or b['type'] in ('crackle', 'willow') else 45
        for q in rng.random(nclk) ** 1.4 * 1.8:
            i = int(q * sr)
            tc[i:i + 60] += (rng.normal(size=60) * np.exp(-np.arange(60) / 9)).astype(np.float32) * rng.uniform(0.3, 1)
        add(tc, t0 + 0.15, rng.uniform(0.2, 0.8), 0.20)
    # reverb
    ir_n = int(1.3 * sr)
    ir = rng.normal(size=ir_n) * np.exp(-np.arange(ir_n) / (0.38 * sr))
    ir /= np.abs(ir).sum() * 0.12
    wetL = fftconvolve(Lc, ir)[:n].astype(np.float32)
    wetR = fftconvolve(Rc, ir[::-1] * 0.95)[:n].astype(np.float32)
    outL, outR = Lc * 0.78 + wetL * 0.35, Rc * 0.78 + wetR * 0.35
    tt = np.arange(n) / sr
    fade = np.minimum(1, tt / 0.8) * np.minimum(1, (T - tt) / 1.5)
    outL, outR = outL * fade, outR * fade
    peak = max(np.abs(outL).max(), np.abs(outR).max(), 1e-6)
    st = np.stack([outL, outR], 1) / peak * 0.88
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((st * 32767).astype('<i2').tobytes())


# --------------------------------------------------------------------------
#  Driver
# --------------------------------------------------------------------------
def _worker_init(args):
    init_scene(*args)


def _render(i):
    return render_frame(i / G['FPS']).tobytes()


def main():
    ap = argparse.ArgumentParser(description="Procedural 3D Diwali video generator")
    ap.add_argument('--width', type=int, default=1080)
    ap.add_argument('--height', type=int, default=1920)
    ap.add_argument('--fps', type=int, default=30)
    ap.add_argument('--duration', type=float, default=30.0)
    ap.add_argument('--out', default=None, help='output .mp4 (or .png with --frame)')
    ap.add_argument('--fast', action='store_true', help='540x960 preview')
    ap.add_argument('--frame', type=float, default=None, help='render a single still at this time (s)')
    ap.add_argument('--no-audio', action='store_true')
    ap.add_argument('--text', default='HAPPY DIWALI')
    ap.add_argument('--subtext', default='Wishing you light & joy')
    ap.add_argument('--font', default=None, help='path to a bold .ttf for the main text')
    ap.add_argument('--sub-font', default=None, help='.ttf for the sub text (use a Devanagari font for Hindi)')
    ap.add_argument('--procs', type=int, default=max(1, cpu_count()))
    a = ap.parse_args()
    if a.fast:
        a.width, a.height = 540, 960
    a.width -= a.width % 4
    a.height -= a.height % 4
    init_args = (a.width, a.height, a.fps, a.duration, a.text, a.subtext, a.font, a.sub_font)
    init_scene(*init_args)

    if a.frame is not None:
        out = a.out or 'diwali_frame.png'
        cv2.imwrite(out, render_frame(a.frame))
        print('saved', out)
        return

    out = a.out or 'diwali_3d.mp4'
    if not shutil.which('ffmpeg'):
        sys.exit('ffmpeg not found on PATH – install it (https://ffmpeg.org) and retry.')
    total = int(a.duration * a.fps)
    wav = None
    if not a.no_audio:
        wav = os.path.splitext(out)[0] + '_audio.wav'
        print('synthesising soundtrack ...')
        synth_audio(wav, a.duration, G['bursts'])
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
           '-s', f'{a.width}x{a.height}', '-r', str(a.fps), '-i', '-']
    if wav:
        cmd += ['-i', wav]
    cmd += ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
            '-profile:v', 'high', '-movflags', '+faststart']
    if wav:
        cmd += ['-c:a', 'aac', '-b:a', '192k', '-shortest']
    cmd += [out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    print(f'rendering {total} frames at {a.width}x{a.height} on {a.procs} process(es) ...')
    with Pool(a.procs, initializer=_worker_init, initargs=(init_args,)) as pool:
        for i, fr in enumerate(pool.imap(_render, range(total), chunksize=2)):
            ff.stdin.write(fr)
            if i % a.fps == 0:
                print(f'  {i / a.fps:5.1f}s / {a.duration:.0f}s', end='\r', flush=True)
    ff.stdin.close()
    ff.wait()
    if wav and os.path.exists(wav):
        os.remove(wav)
    print(f'\ndone ->  {out}')


if __name__ == '__main__':
    main()