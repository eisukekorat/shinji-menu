# -*- coding: utf-8 -*-
"""料理写真の「AI っぽさ」を Gemini で微調整して抜く（本人指示 2026-12-06・明太スパゲッティ。1 枚 約 $0.05）。
構図・皿・机はそのまま、質感だけ自然に。入力 daily_menu/photo/tidy/<name>.png → 出力 img/food_src/2026-12-06/<name>_nat<k>.png"""
import os, sys, io
from pathlib import Path
from google import genai
from google.genai import types
from PIL import Image
H = Path(__file__).resolve().parent.parent
SRC = H.parent/"2026-11-19_daily_menu/photo/tidy"; OUT = H/"img/food_src/2026-12-06"; OUT.mkdir(parents=True, exist_ok=True)
PROMPT = ("Subtly retouch this top-down photo of mentaiko spaghetti so it looks like a real, unedited photo taken in a small "
          "cafe, not a rendered image. Keep the composition, plate, wood table, lighting, colors and the position and size of "
          "every item exactly the same. Only fix the textures: "
          "spaghetti: real boiled strands, slightly irregular and loosely tangled, matte creamy pink sauce clinging unevenly with tiny visible cod-roe grains, no plastic gloss, no perfectly parallel strands; "
          "mentaiko on top: a small irregular spoonful of grainy roe, not a perfect ball; "
          "nori: thin uneven shreds scattered a little randomly; "
          "chicken breast slices: real steamed chicken with visible muscle fibers, slightly uneven thickness and edges, moist, not smooth or waxy; "
          "soft-boiled egg halves: natural, the two yolks slightly different, jammy orange with a slightly uneven surface, whites with a real cut edge. "
          "Natural soft daylight, realistic fine detail and slight imperfection. Do not add or remove ingredients, do not add text.")
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))
n = sys.argv[1]; b = io.BytesIO(); Image.open(SRC/f"{n}.png").convert("RGB").save(b, "JPEG", quality=95)
for k in range(int(sys.argv[2]) if len(sys.argv) > 2 else 1):
    r = client.models.generate_content(model="gemini-3.1-flash-image-preview",
        contents=[types.Part.from_bytes(data=b.getvalue(), mime_type="image/jpeg"), PROMPT],
        config=types.GenerateContentConfig(response_modalities=["IMAGE"]))
    for part in r.candidates[0].content.parts:
        if getattr(part, "inline_data", None) and part.inline_data.data:
            (OUT/f"{n}_nat{k+1}.png").write_bytes(part.inline_data.data); print(k+1, "ok", Image.open(OUT/f"{n}_nat{k+1}.png").size); break
    else: print(k+1, "no image")
