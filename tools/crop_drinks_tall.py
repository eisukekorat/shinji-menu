# -*- coding: utf-8 -*-
"""ドリンク写真を「容器が枠いっぱい」の縦長 3:4 に切り直す（本人指示 2026-12-06: ドリンクが小さくインパクトがない）。
元＝img/drinks_src/relabel（カップ 21）・restyle/b_orange・bottle_2026-12-05（4）・c_espresso.jpg → img/drk_<name>.jpg 270x360。
背景（四隅の色）との差で容器の外枠を取り、上下左右に少し余白を付けて切る。"""
import sys, numpy as np
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parent.parent; S = H/"img/drinks_src"
SRC = {p.stem: p for p in (S/"relabel").glob("*.png")}
SRC["b_orange"] = S/"restyle/b_orange.png"; SRC["c_espresso"] = H/"img/grab_src/c_espresso.raw"   # パウチの写真（drinks_src/c_espresso.jpg は別のカップ写真＝使わない）
for n in ("americano", "cappuccino", "latte", "pure"): SRC["b_" + n] = S/f"bottle_2026-12-05/{n}.jpg"
def box(im):
    import cv2
    a = np.asarray(im.resize((400, int(400 * im.height / im.width)))); h, w = a.shape[:2]
    hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV).astype(int); sat, val = hsv[..., 1], hsv[..., 2]
    edge = np.concatenate([sat[:, :14].ravel(), sat[:, -14:].ravel(), sat[:14].ravel()])
    m = ((sat > np.percentile(edge, 95) + 28) | (val < 95)).astype(np.uint8)   # 色の濃い所（飲み物）と黒（ラベル・コーヒー）
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    k, lab, st, cen = cv2.connectedComponentsWithStats(m)
    i = max(range(1, k), key=lambda j: st[j, 4] - 3 * abs(cen[j][0] - w / 2) * 20)   # 大きくて中央寄りの塊
    x, y, bw, bh = st[i][:4]; f = im.width / 400
    cols = np.where((lab[y:y + bh] == i).mean(axis=0) > 0.5)[0]   # 影を除いた容器の胴（高さの半分以上が埋まる列）
    if len(cols): x, bw = cols.min(), cols.max() + 1 - cols.min()
    return x * f, y * f, (x + bw) * f, (y + bh) * f
FIX = {n: (257, 157, 825, 1303) for n in ("b_americano", "b_cappuccino", "b_latte", "b_pure")}   # ボトル 4 本は同じ構図（白いふたを拾えないので固定）
FIX["c_espresso"] = (21, 14, 246, 286)   # パウチは写真のほぼ全体（300px 角の左寄り 3:4）
FIX["c_coldbrew"] = (335, 215, 709, 929)   # 透明のふたを拾えないので上を足す
for p in (S/"relabel").glob("s_*.png"): FIX[p.stem] = (320, 262, 680, 912)   # スムージーは同じ構図（淡い色は外枠を拾えないので固定）
out = {}
for n, p in sorted(SRC.items()):
    im = Image.open(p).convert("RGB"); l, t, r, b = FIX.get(n) or box(im); bw, bh = r - l, b - t
    ch = max(bh * 1.15, bw * 1.04 * 4 / 3); cw = ch * 3 / 4; cx = (l + r) / 2; top = b + bh * 0.04 - ch   # 下の余白 4%
    cw = min(cw, im.width); ch = min(cw * 4 / 3, im.height); cw = ch * 3 / 4
    x0 = min(max(cx - cw / 2, 0), im.width - cw); y0 = min(max(top, 0), im.height - ch)
    c = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((270, 360), Image.LANCZOS)
    c.save(H/f"img/drk_{n}.jpg", quality=84, optimize=True, progressive=True); out[n] = c
    print(n, im.size, [int(v) for v in (l, t, r, b)])
ns = sorted(out); sh = Image.new("RGB", (9 * 135, 3 * 180), "white")
for i, n in enumerate(ns): sh.paste(out[n].resize((135, 180)), ((i % 9) * 135, (i // 9) * 180))
if len(sys.argv) > 1: sh.save(sys.argv[1], quality=72)
