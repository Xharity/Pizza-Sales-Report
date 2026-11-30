"""
Draw the star schema the way Power BI Desktop's model view shows it:
white table cards with a grey header, fields listed alphabetically with the
sigma icon on summable numbers and a calendar icon on dates, and straight
relationship lines marked 1 and * with the filter direction arrow in the middle.

Tables, columns, types and relationships come from the DuckDB catalogue,
so the picture always matches the database.

Output: images/model_pizza.png   (needs Playwright + Chrome)
"""
from __future__ import annotations

from pathlib import Path

import duckdb
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
con = duckdb.connect(str(ROOT / "data" / "pizza.duckdb"), read_only=True)

FACT = "fact_order_line"
# card positions on the canvas (x, y), like a tidy Power BI model view
POS = {"dim_date": (40, 30), "dim_hour": (40, 370), FACT: (360, 150), "dim_pizza": (680, 130)}
W, ROW, HEAD = 210, 26, 38
NUMERIC = ("DECIMAL", "INTEGER", "SMALLINT", "BIGINT", "DOUBLE")
NOT_SUMMED = {"month_no", "day_of_week", "quarter_no", "hour_key", "date_key", "pizza_key", "order_id", "order_line_id",
              "size_order", "ingredient_count"}

SIGMA = '<span class="ic">&#931;</span>'
CAL = ('<svg class="ic" viewBox="0 0 16 16"><rect x="2" y="3" width="12" height="11" rx="1" fill="none" '
       'stroke="#605E5C" stroke-width="1.2"/><path d="M2 6.5h12M5.5 1.5v3M10.5 1.5v3" stroke="#605E5C" stroke-width="1.2"/></svg>')


def columns(t):
    return con.execute("SELECT column_name, data_type FROM information_schema.columns WHERE table_name = ? "
                       "ORDER BY lower(column_name)", [t]).fetchall()


cards, heights = [], {}
for t, (x, y) in POS.items():
    rows = []
    for name, dtype in columns(t):
        if dtype == "DATE":
            icon = CAL
        elif dtype.startswith(NUMERIC) and name not in NOT_SUMMED:
            icon = SIGMA
        else:
            icon = '<span class="ic"></span>'
        rows.append(f'<div class="f">{icon}<span>{name}</span></div>')
    heights[t] = HEAD + ROW * len(rows) + 10
    cards.append(f'<div class="card" style="left:{x}px;top:{y}px;width:{W}px">'
                 f'<div class="h">{t}</div>{"".join(rows)}</div>')

fks = con.execute("SELECT referenced_table FROM duckdb_constraints() WHERE table_name = ? "
                  "AND constraint_type = 'FOREIGN KEY'", [FACT]).fetchall()
fx, fy = POS[FACT]
fh = heights[FACT]
lines = []
for (dim,) in fks:
    dx, dy = POS[dim]
    dh = heights[dim]
    if dx < fx:   # dimension on the left: line from its right edge to the fact's left edge
        x1, y1 = dx + W, dy + dh / 2
        x2, y2 = fx, fy + fh / 2 + (-30 if dy < fy else 30)
    else:         # dimension on the right
        x1, y1 = dx, dy + dh / 2
        x2, y2 = fx + W, fy + fh / 2
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    ang = __import__("math").degrees(__import__("math").atan2(y2 - y1, x2 - x1))
    one = (x1 + (8 if x2 > x1 else -14), y1 + 20 if y2 < y1 - 5 else y1 - 8)
    many = (x2 + (-14 if x2 > x1 else 6), y2 - 6)
    lines.append(
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#8A8886" stroke-width="1.4"/>'
        f'<g transform="translate({mx},{my}) rotate({ang})"><path d="M-6,-5 L5,0 L-6,5 z" fill="#605E5C"/></g>'
        f'<text x="{one[0]}" y="{one[1]}" class="m">1</text><text x="{many[0]}" y="{many[1] + 4}" class="m">*</text>')

CW, CH = 930, max(POS[t][1] + heights[t] for t in POS) + 40
html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
body {{ margin:0; font-family:'Open Sans','Segoe UI',sans-serif; }}
.canvas {{ position:relative; width:{CW}px; height:{CH}px; background:#FFFFFF; }}
svg.rel {{ position:absolute; left:0; top:0; }}
.card {{ position:absolute; background:#fff; border:1px solid #C8C6C4; border-radius:4px;
         box-shadow:0 1.6px 3.6px rgba(0,0,0,.13),0 .3px .9px rgba(0,0,0,.11); padding-bottom:10px; }}
.h {{ height:{HEAD}px; line-height:{HEAD}px; padding:0 12px; background:#F3F2F1; border-bottom:1px solid #E1DFDD;
      border-radius:4px 4px 0 0; font-size:14px; font-weight:600; color:#252423; }}
.f {{ height:{ROW}px; display:flex; align-items:center; padding:0 12px; font-size:13px; color:#252423; }}
.ic {{ display:inline-flex; width:16px; height:16px; margin-right:8px; font-size:12px; color:#605E5C;
       justify-content:center; align-items:center; }}
.m {{ font-size:15px; fill:#323130; font-weight:600; }}
</style></head><body><div class="canvas">
<svg class="rel" width="{CW}" height="{CH}">{''.join(lines)}</svg>{''.join(cards)}</div></body></html>"""

tmp = ROOT / "images" / "_model.html"
tmp.write_text(html)
out = ROOT / "images" / "model_pizza.png"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = b.new_page(viewport={"width": CW, "height": CH}, device_scale_factor=2)
    pg.goto(tmp.as_uri())
    pg.wait_for_timeout(300)
    pg.locator(".canvas").screenshot(path=str(out))
    b.close()
tmp.unlink()
print("wrote", out)
