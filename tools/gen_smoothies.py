# -*- coding: utf-8 -*-
"""スムージー 10 品（ウィニー 2026-12-06 16:17 の一覧）の写真を Gemini で作る（本人指示 2026-12-06: 他のドリンクと同じ感じで。1 枚 約 $0.05）。
見本＝ラベル描き替え済みのカップ（img/drinks_src/relabel/m_ichigo.png）。同じカップ・同じ黒い SHINJI ラベル・同じ背景で、中身だけスムージーにする。
出力 img/drinks_src/relabel/s_<name>.png（crop_drinks_tall.py がそのまま拾う）。引数で対象を絞れる。実物の写真が来たら差し替える。"""
import os, sys
from pathlib import Path
from google import genai
from google.genai import types
H = Path(__file__).resolve().parent.parent
OUT = H/"img/drinks_src/relabel"
REF = (OUT/"m_ichigo.png").read_bytes()
ITEMS = {
 "s_orange": "blended Thai honey tangerine (mandarin orange) smoothie: uniform bright orange, opaque",
 "s_lime": "blended lime smoothie (Thai manao pan): uniform very pale whitish green, opaque and frosty",
 "s_strawberry": "blended strawberry smoothie: uniform bright red-pink with tiny strawberry seeds",
 "s_mixberry": "blended mixed berry smoothie: uniform deep purple-magenta with tiny berry specks",
 "s_strawberry_yogurt": "blended strawberry yogurt smoothie: uniform creamy pastel pink, thick",
 "s_avocado": "blended avocado smoothie: uniform pale creamy avocado green, thick and smooth",
 "s_avocado_matcha": "blended avocado matcha smoothie: uniform creamy green, a little deeper matcha green than plain avocado, thick and smooth",
 "s_avocado_honey": "blended avocado honey smoothie: uniform pale creamy avocado green with thin golden honey streaks on the inside wall of the cup",
 "s_avocado_yogurt": "blended avocado Greek yogurt smoothie: uniform very pale creamy green, almost off-white, very thick",
 "s_avocado_mango": "blended avocado mango smoothie: uniform creamy yellow-green, thick and smooth",
}
PROMPT = ("This image is a product photo of an iced drink from a small Japanese cafe. Create a new photo of a different drink from the same cafe, "
          "shot in exactly the same way: the same clear plastic cup without lid or straw, the same black vertical SHINJI label in the same position "
          "(copy the label exactly as it is), the same plain warm off-white seamless background, the same soft window light from the left, "
          "same camera angle, whole cup visible with the same margin. "
          "The cup is filled to the same level with a {d}. It is a blended ice smoothie (frappe): fine slushy texture all the way through, "
          "slightly domed frosty top, light condensation on the cup. No ice cubes, no layers, no whipped cream, no fruit pieces or garnish on top, "
          "no extra objects, no extra text. Photorealistic, square 1:1.")
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))
for n in (sys.argv[1:] or list(ITEMS)):
    try:
        r = client.models.generate_content(model="gemini-3.1-flash-image-preview",
            contents=[types.Part.from_bytes(data=REF, mime_type="image/png"), PROMPT.format(d=ITEMS[n])],
            config=types.GenerateContentConfig(response_modalities=["IMAGE"]))
        for part in r.candidates[0].content.parts:
            if getattr(part, "inline_data", None) and part.inline_data.data:
                (OUT/f"{n}.png").write_bytes(part.inline_data.data); print(n, "ok", flush=True); break
        else:
            print(n, "no image", flush=True)
    except Exception as e:
        print(n, "ERR", str(e)[:200], flush=True)
