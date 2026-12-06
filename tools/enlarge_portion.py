# -*- coding: utf-8 -*-
"""料理写真の「皿に対して盛りが小さく見える」のを Gemini で直す（本人指示 2026-12-06・ハンバーグ。1 枚 約 $0.05）。
入力＝daily_menu/photo/tidy/<name>.png → 出力 img/food_src/2026-12-06/<name>_big.png。皿・机・光・真上の角度はそのまま。"""
import os, sys, io
from pathlib import Path
from google import genai
from google.genai import types
from PIL import Image
H = Path(__file__).resolve().parent.parent
SRC = H.parent/"2026-11-19_daily_menu/photo/tidy"; OUT = H/"img/food_src/2026-12-06"; OUT.mkdir(parents=True, exist_ok=True)
PROMPT = ("Edit this real top-down food photo. Keep the same pale green plate, the same light wood table, the same lighting and "
          "the same camera angle and framing. Make the serving look generous so the food fills most of the plate: the three "
          "Japanese hamburg steaks with demi-glace sauce clearly larger and thicker, a bigger mound of white rice, and a fuller "
          "portion of sauteed spinach with corn. Same dish, same ingredients, same arrangement (hamburg steaks at the top, rice "
          "at the bottom, spinach in the center), only bigger so that only a narrow rim of the plate stays empty. "
          "Photorealistic, appetizing. Do not add new ingredients, garnish, cutlery or text.")
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))
for n in sys.argv[1:]:
    b = io.BytesIO(); Image.open(SRC/f"{n}.png").convert("RGB").save(b, "JPEG", quality=95)
    r = client.models.generate_content(model="gemini-3.1-flash-image-preview",
        contents=[types.Part.from_bytes(data=b.getvalue(), mime_type="image/jpeg"), PROMPT],
        config=types.GenerateContentConfig(response_modalities=["IMAGE"]))
    for part in r.candidates[0].content.parts:
        if getattr(part, "inline_data", None) and part.inline_data.data:
            (OUT/f"{n}_big.png").write_bytes(part.inline_data.data); print(n, "ok", Image.open(OUT/f"{n}_big.png").size); break
    else: print(n, "no image")
