#!/usr/bin/env python3
"""Generate ground-truth-known test pages: scanned-image PDFs (no text layer)."""
import json, os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(__file__), "tests")
os.makedirs(OUT, exist_ok=True)

def font(size, cjk=False):
    candidates = []
    if cjk:
        candidates = ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
                      "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
                      "/usr/share/fonts/opentype/noto/NotoSansJP-Regular.otf"]
    candidates += ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                   "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
    for c in candidates:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()

import glob
print("fonts available:", glob.glob("/usr/share/fonts/**/*", recursive=True)[:20])

EN_LINES = [
    "The quick brown fox jumps over the lazy dog.",
    "Document parsing on CPU should be fast and accurate.",
    "Invoice number 2026-1147 total amount is 12840 yen.",
    "OCRia nano claims 426 milliseconds per page on one core.",
]
JP_LINES = [
    "文書解析は重い処理だと思われてきた。",
    "しかし小さなモデルでも十分に速い場合がある。",
    "請求書番号は2026年1147番、合計は12840円です。",
]
TABLE_ROWS = [["Item", "Qty", "Price"], ["Apple", "3", "300"], ["Banana", "5", "250"], ["Total", "", "550"]]

def render(lines, fname, cjk=False, table=None):
    W, H = 1240, 1754  # A4 @150dpi approx
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    f_title = font(44, cjk); f = font(32, cjk); f_s = font(28, cjk)
    y = 120
    d.text((100, y), lines[0], fill="black", font=f_title); y += 110
    for ln in lines[1:]:
        d.text((100, y), ln, fill="black", font=f); y += 70
    if table:
        y += 40
        colx = [100, 500, 800]
        for r, row in enumerate(table):
            for c, cell in enumerate(row):
                d.text((colx[c], y), cell, fill="black", font=f_s)
                d.rectangle([colx[c]-10, y-8, (colx[c+1]-20 if c < 2 else 1100), y+48], outline="black", width=2)
            y += 64
    p = os.path.join(OUT, fname)
    img.save(p.replace(".pdf", ".png"))
    img.save(p, "PDF", resolution=150.0)  # image-only PDF, no text layer
    return p

gt = {}
gt["en"] = "\n".join(EN_LINES)
render(EN_LINES, "page_en.pdf")
gt["jp"] = "\n".join(JP_LINES)
render(JP_LINES, "page_jp.pdf", cjk=True)
gt["table"] = "\n".join(EN_LINES[:2])
render(EN_LINES[:2], "page_table.pdf", table=TABLE_ROWS)
gt["table_cells"] = [c for row in TABLE_ROWS for c in row if c]

with open(os.path.join(OUT, "ground_truth.json"), "w", encoding="utf-8") as fh:
    json.dump(gt, fh, ensure_ascii=False, indent=2)
print("wrote", os.listdir(OUT))
