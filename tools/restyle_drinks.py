# -*- coding: utf-8 -*-
"""Web メニューのドリンク写真（Grab の 300px）を Gemini で撮り直し風に整える（本人 OK 2026-12-05「全体的にやっちゃっていい」・1 枚 約 $0.05）。
見本＝ウィニーのボトル写真（明るい生成りの無地背景・柔らかい窓光）。中身・層・トッピング・容器はそのまま。
入力 img/grab_src/<name>.raw → 出力 img/drinks_src/restyle/<name>.png。引数で対象を絞れる。Espresso はウィニー OK のため対象外。"""
import os, sys, io
from pathlib import Path
from google import genai
from google.genai import types
from PIL import Image
H = Path(__file__).resolve().parent.parent
SRC = H/"img/grab_src"; OUT = H/"img/drinks_src/restyle"; OUT.mkdir(parents=True, exist_ok=True)
STYLE = (H/"img/drinks_src/bottle_2026-12-05/latte.jpg").read_bytes()
PROMPT = ("The first image is a real product photo of a drink from a small Japanese cafe. The second image is the style reference. "
          "Re-shoot the FIRST drink as a clean, high-resolution studio product photo in the style of the second image: "
          "plain warm off-white seamless background, soft natural window light from the left with a faint shadow, drink standing "
          "centered on a plain light surface, whole container visible with some margin, front view at eye level. "
          "Keep exactly the same drink: same cup or bottle shape, same colors, same layers, same ice, same toppings and fruit, "
          "same SHINJI label in the same position. Do not add a lid, dome or straw that is not in the first image. Remove props, hands, plates, leaves, packaging and any other objects. "
          "Photorealistic, square 1:1. Do not add new ingredients or text.")
NAMES = [p.stem for p in sorted(SRC.glob("*.raw")) if p.stem not in ("c_espresso",)]
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))
for n in (sys.argv[1:] or NAMES):
    b = io.BytesIO(); Image.open(SRC/f"{n}.raw").convert("RGB").save(b, "JPEG", quality=95)
    try:
        r = client.models.generate_content(model="gemini-3.1-flash-image-preview",
            contents=[types.Part.from_bytes(data=b.getvalue(), mime_type="image/jpeg"),
                      types.Part.from_bytes(data=STYLE, mime_type="image/jpeg"), PROMPT],
            config=types.GenerateContentConfig(response_modalities=["IMAGE"]))
        for part in r.candidates[0].content.parts:
            if getattr(part, "inline_data", None) and part.inline_data.data:
                (OUT/f"{n}.png").write_bytes(part.inline_data.data); print(n, "ok", flush=True); break
        else:
            print(n, "no image", flush=True)
    except Exception as e:
        print(n, "ERR", str(e)[:200], flush=True)
