"""
Write report/executive_brief.html (preview) and report/brief_content.json (read by build_pptx.js).
All figures were checked by validate_findings.py. Render page images with render_brief.py.
"""
import json
from pathlib import Path

import duckdb
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
con = duckdb.connect(str(ROOT / "data" / "pizza.duckdb"), read_only=True)
weak = con.execute("SELECT pizza_name, category, pizzas_sold, orders, revenue FROM vw_pizza_type "
                   "ORDER BY revenue LIMIT 5").fetchall()
WEAK = [[n.replace("The ", "").replace(" Pizza", ""), c, f"{int(s):,}", f"{o:,}", f"${int(float(r) + 0.5):,}"] for n, c, s, o, r in weak]
WEAK_ROWS = "".join(f"<tr><td>{a}</td><td>{b}</td><td class=r>{c}</td><td class=r>{d}</td><td class=r>{e}</td></tr>"
                    for a, b, c, d, e in WEAK)

CSS = """
<style>
  @font-face { font-family: "Bitter"; src: url("../assets/fonts/bitter-latin-400-normal.woff2") format("woff2"); font-weight: 400; }
  @font-face { font-family: "Bitter"; src: url("../assets/fonts/bitter-latin-700-normal.woff2") format("woff2"); font-weight: 700; }
  @font-face { font-family: "Archivo"; src: url("../assets/fonts/archivo-latin-400-normal.woff2") format("woff2"); font-weight: 400; }
  @font-face { font-family: "Archivo"; src: url("../assets/fonts/archivo-latin-500-normal.woff2") format("woff2"); font-weight: 500; }
  @font-face { font-family: "Archivo"; src: url("../assets/fonts/archivo-latin-600-normal.woff2") format("woff2"); font-weight: 600; }
  @font-face { font-family: "Archivo"; src: url("../assets/fonts/archivo-latin-700-normal.woff2") format("woff2"); font-weight: 700; }
  :root { --basil: #8A5E08; --sage: #EDD39C; --band: #FFFDF8; --line: #DCDFE4; --tint: #FBF3E0;
          --tomato: #B5432A; --tomato-tint: #F8E6E1; --tomato-ink: #9A3520; --ink: #23262B; --sub: #3D424A; --char: #2E3238; }
  @page { size: 1600px 1520px; margin: 0; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: "Archivo", Arial, sans-serif; color: var(--ink); background: #fff; width: 1600px; font-variant-numeric: tabular-nums; }
  .page { width: 1600px; height: 1520px; position: relative; background: #FFFDF8; }
  .band { background: var(--band); padding: 40px 60px 26px; }
  .meta { display: flex; justify-content: space-between; font-size: 14px; }
  .meta .where { font-weight: 600; color: var(--basil); }
  .meta .who { text-align: right; line-height: 1.5; }
  h1 { font-family: "Bitter", Georgia, serif; font-weight: 700; font-size: 38px; line-height: 1.15; margin-top: 14px; max-width: 1380px; }
  .lede { font-size: 17px; line-height: 1.6; margin-top: 14px; max-width: 1300px; }
  .kpis { display: grid; grid-template-columns: repeat(6, 1fr); gap: 12px; margin-top: 22px; }
  .kpi { background: #fff; border-left: 7px solid #C98A12; border-radius: 6px; padding: 12px 15px; }
  .kpi.alert { background: var(--tomato-tint); border-left-color: var(--tomato); }
  .kpi .top { display: flex; justify-content: space-between; align-items: flex-start; }
  .kpi .l { font-size: 13.5px; font-weight: 600; padding-top: 3px; }
  .kpi .ic { width: 34px; height: 34px; border-radius: 50%; background: var(--tint); color: var(--basil); display: flex; align-items: center; justify-content: center; flex: none; }
  .kpi .ic svg { width: 21px; height: 21px; }
  .kpi.alert .ic { background: #F6D5CD; color: var(--tomato-ink); }
  .kpi .v { font-size: 32px; font-weight: 700; color: var(--char); margin-top: -4px; }
  .kpi.alert .v { color: var(--tomato-ink); }
  .kpi .s { font-size: 12.8px; margin-top: 1px; }
  .content { padding: 22px 60px 0; }
  .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; }
  .card { background: #fff; border: 1.5px solid var(--line); border-radius: 10px; overflow: hidden; display: flex; flex-direction: column; }
  .card .head { padding: 15px 20px 0; }
  .card .k { font-size: 13.5px; font-weight: 600; color: var(--basil); }
  .card.alert .k { color: var(--tomato-ink); }
  .card h3 { font-family: "Bitter", Georgia, serif; font-size: 19px; line-height: 1.25; font-weight: 700; margin-top: 4px; min-height: 48px; }
  .card .sub { font-size: 13px; color: var(--sub); margin-top: 3px; }
  .card img { width: 100%; display: block; padding: 6px 12px 4px; }
  .card .story { margin-top: auto; background: var(--tint); padding: 12px 20px 14px; font-size: 13.6px; line-height: 1.48; }
  .card.alert .story { background: var(--tomato-tint); }
  .card .story b { font-weight: 600; }
  .foot { position: absolute; left: 60px; right: 60px; bottom: 18px; font-size: 12px; color: var(--sub); display: flex; justify-content: space-between; }
  h2 { font-family: "Bitter", Georgia, serif; font-size: 24px; font-weight: 700; margin: 6px 0 12px; }
  .pairs { display: grid; gap: 10px; }
  .pair { background: #fff; display: grid; grid-template-columns: 0.85fr 1.6fr; gap: 0; border: 1.5px solid var(--line); border-radius: 10px; overflow: hidden; }
  .pair .f { background: var(--tint); padding: 11px 18px; font-weight: 600; font-size: 15px; line-height: 1.45; }
  .pair.alert .f { background: var(--tomato-tint); }
  .pair .a { padding: 11px 18px; font-size: 15px; line-height: 1.45; }
  .pair.head { background: none; border: none; }
  .pair.head .f, .pair.head .a { background: none; font-family: "Bitter", Georgia, serif; font-size: 20px; font-weight: 700; padding: 0 18px 2px; }
  .two { display: grid; grid-template-columns: 1fr 1fr; gap: 26px; margin-top: 22px; align-items: start; }
  .tech p { font-size: 15px; line-height: 1.6; margin-bottom: 10px; }
  .model { background: #fff; border: 1.5px solid var(--line); border-radius: 10px; padding: 14px 18px; }
  .model img { width: 100%; display: block; margin-top: 8px; }
  .model .sub { font-size: 13px; color: var(--sub); }
  .tables { display: grid; grid-template-columns: 1.25fr 1fr; gap: 26px; margin-top: 22px; }
  .tbox { background: #fff; border: 1.5px solid var(--line); border-radius: 10px; overflow: hidden; }
  .tbox h3 { font-family: "Bitter", Georgia, serif; font-size: 19px; padding: 14px 18px 2px; }
  .tbox .sub { font-size: 13px; color: var(--sub); padding: 0 18px 10px; }
  table { width: 100%; border-collapse: collapse; font-size: 14px; }
  th { text-align: left; background: #F3E3BF; padding: 8px 18px; font-weight: 600; }
  td { padding: 7px 18px; border-top: 1px solid var(--line); }
  .r { text-align: right; }
  .railwrap { display: grid; grid-template-columns: 290px 1fr; gap: 20px; padding: 18px 60px 0; }
  .rail { display: flex; flex-direction: column; gap: 12px; background: #F9EFD6; border-radius: 12px; padding: 14px; }
  .rail .kpi { padding: 14px 16px; flex: 1; }
  .rail .kpi .v { font-size: 34px; margin-top: 4px; }
  .grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
  .grid2 .card h3 { min-height: 0; font-size: 18px; }
  .grid2 .card .head { padding: 12px 18px 0; }
  .grid2 .card img { padding: 4px 10px 2px; }
  .grid2 .card .story { font-size: 13.2px; padding: 9px 18px 10px; line-height: 1.42; }
  .kpis.three { grid-template-columns: repeat(3, 1fr); gap: 16px; }
  .kpis.three .kpi { padding: 14px 18px; }
  .kpis.three .kpi .v { font-size: 30px; }
  .sellers { padding: 20px 60px 0; }
  .sellers .colhead { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 8px; font-family: "Bitter", Georgia, serif; font-size: 20px; font-weight: 700; }
</style>
"""


ICONS = {
    "money": '<rect x="2.5" y="6" width="19" height="12" rx="2"/><circle cx="12" cy="12" r="2.8"/><path d="M6 9.5v5M18 9.5v5"/>',
    "receipt": '<path d="M6 3h12v18l-2-1.5-2 1.5-2-1.5-2 1.5-2-1.5L6 21z"/><path d="M9 8h6M9 12h6M9 16h3"/>',
    "bag": '<path d="M5 8h14l-1 12H6z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/>',
    "star": '<path d="M12 3l2.7 5.6 6.1.8-4.5 4.2 1.1 6-5.4-3-5.4 3 1.1-6-4.5-4.2 6.1-.8z"/>',
    "down": '<path d="M3 6l6 6 4-4 8 8"/><path d="M15 16h6v-6"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "plate": '<circle cx="13" cy="12" r="7.5"/><circle cx="13" cy="12" r="4"/><path d="M3 4v6M3 14v6M1.8 4v4a1.2 1.2 0 0 0 2.4 0V4"/>',
    "calendar": '<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    "quiet": '<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4M9 15h6"/>',
    "burger": '<path d="M4 11a8 6 0 0 1 16 0z"/><path d="M3.5 14.5h17"/><path d="M5 18h14a1.5 1.5 0 0 1-1.5 2h-11A1.5 1.5 0 0 1 5 18z"/>',
    "daily": '<path d="M4 20V10M10 20V5M16 20v-7M22 20H2"/>',
    "pizza": '<path d="M12 21L3.5 6.5a12 12 0 0 1 17 0z"/><path d="M5.2 9.3a9.5 9.5 0 0 1 13.6 0"/><circle cx="10" cy="12" r="1"/><circle cx="14" cy="11.5" r="1"/><circle cx="12" cy="16" r="1"/>',
    "closed": '<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4M9.5 12.5l5 5M14.5 12.5l-5 5"/>',
}


SPEC = {"pages": []}


def kpi(l, v, s, icon, alert=False):
    SPEC["pages"][-1]["kpis"].append(dict(label=l, value=v, sub=s, icon=icon, alert=alert))
    svg = (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
           f'stroke-linejoin="round">{ICONS[icon]}</svg>')
    return (f'<div class="kpi{" alert" if alert else ""}"><div class="top"><div class="l">{l}</div><div class="ic">{svg}</div></div>'
            f'<div class="v">{v}</div><div class="s">{s}</div></div>')


def card(k, h3, sub, img, story, alert=False):  # noqa: C901
    SPEC["pages"][-1]["cards"].append(dict(kicker=k, title=h3, sub=sub, img=img, story=story.replace('&amp;', '&'), alert=alert))
    return (f'<div class="card{" alert" if alert else ""}"><div class="head"><div class="k">{k}</div><h3>{h3}</h3>'
            f'<div class="sub">{sub}</div></div><img src="../images/dashboard/{img}" alt="{k}">'
            f'<div class="story">{story}</div></div>')


def band(where, h1, lede, kpis=""):
    SPEC["pages"][-1].update(where=where, title=h1, lede=lede)
    return (f'<div class="band"><div class="meta"><div class="where">{where}</div>'
            f'<div class="who">Prepared by <b>Charity Umoh</b><br>Business Analyst, Business Intelligence</div></div>'
            f'<h1>{h1}</h1>{f"<p class=lede>{lede}</p>" if lede else ""}{kpis}</div>')



WHERE = "Pizza orders, January to December 2015"

SPEC['pages'].append({'kpis': [], 'cards': [], 'layout': 'rail'})
p1 = band(
    WHERE,
    "Friday evenings led demand, and large pizzas brought in 46% of revenue.",
    "The restaurant generated $817,860 from 21,350 orders in 2015, averaging $38.31 and 2.32 pizzas per order. July "
    "had the most orders, while October was nearly as busy per trading day. Friday was the busiest weekday, with most "
    "of its lead coming after 7 p.m. Classic pizzas led on volume, and large pizzas accounted for nearly half of revenue.") + \
    '<div class="railwrap"><div class="rail">' + \
    kpi("Total revenue", "$817,860", "January to December 2015", "money") + \
    kpi("Average order value", "$38.31", "revenue per order", "bag") + \
    kpi("Total pizzas sold", "49,574", "across 32 pizza types", "pizza") + \
    kpi("Total orders", "21,350", "59.6 per trading day", "receipt") + \
    kpi("Pizzas per order", "2.32", "average across all orders", "plate") + \
    kpi("No recorded orders", "7 days", "358 trading days in 2015", "closed", True) + \
    '</div><div class="grid2">' + "".join([
    card("Orders by weekday", "Friday pulled ahead after 7 p.m.",
         "Total orders by day of the week", "01_weekday.png",
         "Friday averaged 70.8 orders per trading day, compared with 50.5 on Sunday. After 7 p.m., Friday averaged 22.4 "
         "orders, compared with 12.8 from Monday to Thursday. That evening gap is where Friday's staffing needs differ most."),
    card("Monthly orders", "October had the fewest orders but the second-highest daily average",
         "Total orders by month", "02_month.png",
         "July led with 62.4 orders per trading day, followed by October at 61.0. Four Mondays in October had no orders "
         "recorded. The daily averages give a fairer comparison of days with recorded sales.", True),
    card("Revenue by category", "All four categories contributed a similar share of revenue",
         "Share of revenue by pizza category", "03_category_share.png",
         "Revenue shares ranged from 23.7% for Veggie to 26.9% for Classic. Chicken had the smallest range, with six "
         "pizza types, and earned the most revenue per type at $32,653."),
    card("Revenue by size", "Large pizzas generated nearly half of revenue",
         "Share of revenue by pizza size", "04_size_share.png",
         "Large pizzas made up 38% of pizzas sold and 45.9% of revenue. They averaged $19.80 each, compared with $12.36 "
         "for small pizzas. Medium and small pizzas contributed 30.5% and 21.8% of revenue, respectively."),
    card("Volume by category", "Classic sold the most pizzas, while Chicken earned more per pizza",
         "Pizzas sold by category, with average price per pizza", "05_category_sold.png",
         "Classic sold 14,888 pizzas, about 30% of total volume, at an average price of $14.78. Chicken sold 11,050 at "
         "an average of $17.73. The higher average price helped Chicken earn a similar share of revenue on fewer pizzas."),
    card("Orders by hour", "Orders peaked at noon and again at 6 p.m.",
         "Total orders by hour of the day", "06_hour.png",
         "Noon was the busiest hour with 2,520 orders, followed by 6 p.m. with 2,399. Dinner accounted for 39% of orders "
         "and lunch for 29%. Orders fell to about 1,470 an hour at 2 p.m. and 3 p.m."),
]) + "</div></div>"

SPEC['pages'].append({'kpis': [], 'cards': [], 'layout': 'sellers'})
p2 = band(
    WHERE,
    "Classic Deluxe led on orders. Thai Chicken led on revenue.",
    "Classic Deluxe, Barbecue Chicken and Thai Chicken ranked in the top five for revenue, pizzas sold and orders. Classic "
    "Deluxe appeared on the most orders, while Chicken pizzas took the top three revenue spots. At the other end, Brie "
    "Carre, Mediterranean and Spinach Supreme ranked in the bottom five on all three measures, making them the first "
    "candidates for a closer menu review.",
    '<div class="kpis three">'
    + kpi("Highest revenue", "Thai Chicken", "$43,434 from 2,371 pizzas", "star")
    + kpi("Most orders", "Classic Deluxe", "2,329 orders, 2,453 pizzas", "pizza")
    + kpi("Lowest on every measure", "Brie Carre", "$11,589 from 490 pizzas on 480 orders", "down", True)
    + "</div>",
) + '<div class="sellers"><div class="grid2">' + "".join([
    card("Top five by revenue", "Chicken pizzas took the top three revenue spots",
         "Revenue by pizza type", "07_top_revenue.png",
         "Thai Chicken led at $43,434, followed by Barbecue Chicken at $42,768 and California Chicken at $41,410. The "
         "five highest-earning pizzas generated 24.5% of total revenue."),
    card("Bottom five by revenue", "Brie Carre earned the least despite its premium price",
         "Revenue by pizza type", "08_bottom_revenue.png",
         "Brie Carre is available in one size, a small priced at $23.65. It sold 490 pizzas and generated $11,589. "
         "Together, the five lowest-earning pizzas accounted for 8.8% of revenue.", True),
    card("Top five by pizzas sold", "Just 82 pizzas separated first and fifth place",
         "Pizzas sold by pizza type", "09_top_quantity.png",
         "Classic Deluxe sold 2,453 pizzas, while fifth-ranked Thai Chicken sold 2,371. The five highest-volume types "
         "sold 12,096 pizzas, about a quarter of all pizzas sold."),
    card("Bottom five by pizzas sold", "Brie Carre sold about half as many as the next-lowest pizza",
         "Pizzas sold by pizza type", "10_bottom_quantity.png",
         "Brie Carre sold 490 pizzas. The other four in the bottom five sold between 934 and 961. Calabrese and "
         "Soppressata averaged more than $17 per pizza and ranked higher on revenue than on volume.", True),
    card("Top five by orders", "Classic Deluxe appeared on about one in nine orders",
         "Orders containing each pizza type", "11_top_orders.png",
         "Classic Deluxe appeared on 2,329 orders. Hawaiian and Pepperoni were close behind at 2,280 and 2,278. Both "
         "ranked higher on orders than on revenue, with average prices of $13.33 and $12.47, respectively."),
    card("Bottom five by orders", "Three pizzas consistently ranked near the bottom",
         "Orders containing each pizza type", "12_bottom_orders.png",
         "Brie Carre, Mediterranean and Spinach Supreme were in the bottom five for orders, pizzas sold and revenue. "
         "Brie Carre appeared on 480 orders, about 2% of the total. Compare ingredient costs and contribution per pizza "
         "to see what each dish adds to the menu.", True),
]) + "</div></div>"

HOW = ["I modelled 48,620 pizza order lines in DuckDB using a star schema with date, hour and pizza dimensions. The "
       "date dimension includes every day of 2015, so dates without recorded orders stay visible.",
       "I built 11 SQL views and eight data-quality checks, then used Python to recalculate 112 figures from the raw "
       "file. All 112 matched the SQL results.",
       "I exported the model for Power BI with DAX measures and a report theme."]
pairs = [
    ("Friday's lead came mainly after 7 p.m.",
     "Review kitchen and delivery cover against Friday orders by hour, with particular attention to the period after 7 p.m.", False),
    ("Large pizzas generated 46% of revenue, and Chicken pizzas led the revenue rankings.",
     "Test featuring a large Chicken pizza alongside existing Classic offers. Track average order value and contribution "
     "per order during the test.", False),
    ("Brie Carre, Mediterranean and Spinach Supreme ranked in the bottom five on all three measures.",
     "Review ingredient cost and contribution per pizza before proposing changes to recipe, price or menu placement.", True),
    ("Brie Carre sold 490 pizzas and came in one size at $23.65.",
     "If the cost review supports a test, change one thing at a time, either size or price. Compare weekly units sold and "
     "contribution with a comparable period before the test.", True),
    ("Four October Mondays had no recorded orders.",
     "Confirm whether these were closures or gaps in the till records. Record closures explicitly so future reports can "
     "distinguish them from missing sales data.", True),
]
SPEC['pages'].append({'kpis': [], 'cards': [], 'layout': 'findings'})
p3 = band(WHERE, "Plan for Friday evenings, test large-pizza offers and review three menu items.", "") + \
    '<div class="content"><div class="pairs"><div class="pair head"><div class="f">Finding</div><div class="a">Proposed action</div></div>' + \
    "".join(f'<div class="pair{" alert" if al else ""}"><div class="f">{f}</div><div class="a">{a}</div></div>' for f, a, al in pairs) + \
    '</div><div class="two"><div class="tech"><h2>How I built it</h2>' + "".join(f"<p>{h}</p>" for h in HOW) + \
    '<div class="tbox" style="margin-top:18px"><h3>Five lowest earning pizza types</h3>' \
    '<div class="sub">Ranked by revenue, with pizzas sold and orders</div>' \
    '<table><tr><th>Pizza</th><th>Category</th><th class=r>Pizzas sold</th><th class=r>Orders</th><th class=r>Revenue</th></tr>' + WEAK_ROWS + '</table></div>' \
    '</div><div class="model"><h2>Data model</h2><div class="sub">Star schema as it appears in Power BI model view: one fact table of pizza lines, three dimensions, one-to-many relationships.</div>' \
    '<img src="../images/model_pizza.png" alt="Data model"></div></div></div>'

FOOT = ["Source: pizza order records for 2015, 48,620 order lines across 32 pizza types. Every figure is reconciled between SQL and the raw file.",
        "Orders count each order once per pizza type it contains. Revenue is the price paid for each pizza line.",
        "Trading days are days with at least one order: 358 in 2015. Lunch is 11 a.m. to 2 p.m.; dinner is 5 p.m. to 9 p.m."]
pages = [p1, p2, p3]
body = "".join(f'<section class="page">{p}<div class="foot"><span>{FOOT[i]}</span><span>Page {i + 1} of 3</span></div></section>\n'
               for i, p in enumerate(pages))
html = ('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<title>Pizza Sales Analytics</title>\n'
        + CSS + '</head>\n<body>\n' + body + '</body>\n</html>\n')
(ROOT / "report").mkdir(exist_ok=True)
(ROOT / "report" / "executive_brief.html").write_text(html)

for pg in SPEC["pages"]:
    for c in pg["cards"]:
        w, h = Image.open(ROOT / "images" / "dashboard" / c["img"]).size
        c["aspect"] = h / w
SPEC["pages"][2].update(pairs=[dict(finding=f, action=a, alert=al) for f, a, al in pairs], how=HOW, weak=WEAK)
mw, mh = Image.open(ROOT / "images" / "model_pizza.png").size
SPEC.update(model_aspect=mh / mw, icons=ICONS, footers=FOOT)
(ROOT / "report" / "brief_content.json").write_text(json.dumps(SPEC, indent=1))
print("brief written")
