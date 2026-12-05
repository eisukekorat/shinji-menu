# -*- coding: utf-8 -*-
"""restyle 済みのドリンク写真のラベルを、旧「SHINO OSETO」から新しい黒い SHINJI ラベルに描き替える（本人 OK 2026-12-05・1 枚 約 $0.05）。
見本＝ウィニーのボトル写真のラベル。入力 img/drinks_src/restyle/<name>.png → 出力 img/drinks_src/relabel/<name>.png。引数で対象を絞れる。"""
import os, sys
from pathlib import Path
from google import genai
from google.genai import types
H = Path(__file__).resolve().parent.parent
SRC = H/"img/drinks_src/restyle"; OUT = H/"img/drinks_src/relabel"; OUT.mkdir(parents=True, exist_ok=True)
REF = (H/"img/drinks_src/bottle_2026-12-05/americano.jpg").read_bytes()
PROMPT = ("Edit the FIRST image only. Replace the label sticker on the cup or bottle with the label shown on the bottle in the SECOND image: "
          "a tall narrow black rectangular sticker with the big white word SHINJI written vertically (rotated, reading bottom to top), "
          "small white Japanese text 信自珈琲＆お弁当 beside it, and 'COFFEE & BENTO / Since 2023' at the bottom. "
          "Place it upright in the same position as the old label on the front of the container, sized to fit the container, following its curve. "
          "Remove the old label completely. Keep everything else exactly the same: drink, colors, layers, ice, toppings, container, background, "
          "lighting, framing. Photorealistic, square 1:1. No other text.")
NAMES = [p.stem for p in sorted(SRC.glob("*.png")) if p.stem != "b_orange"]
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))
for n in (sys.argv[1:] or NAMES):
    try:
        r = client.models.generate_content(model="gemini-3.1-flash-image-preview",
            contents=[types.Part.from_bytes(data=(SRC/f"{n}.png").read_bytes(), mime_type="image/png"),
                      types.Part.from_bytes(data=REF, mime_type="image/jpeg"), PROMPT],
            config=types.GenerateContentConfig(response_modalities=["IMAGE"]))
        for part in r.candidates[0].content.parts:
            if getattr(part, "inline_data", None) and part.inline_data.data:
                (OUT/f"{n}.png").write_bytes(part.inline_data.data); print(n, "ok", flush=True); break
        else:
            print(n, "no image", flush=True)
    except Exception as e:
        print(n, "ERR", str(e)[:200], flush=True)
