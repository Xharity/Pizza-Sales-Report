"""
Recompute every figure in the brief from the raw CSV with pandas and check it
against the SQL views. Exits 1 if any figure differs.
"""
from __future__ import annotations

import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
con = duckdb.connect(str(ROOT / "data" / "pizza.duckdb"), read_only=True)
q = lambda s: float(con.execute(s).fetchone()[0])  # noqa: E731

v = pd.read_csv(ROOT / "data" / "raw" / "pizza_sales.csv")
v["date"] = pd.to_datetime(v.order_date, format="%d-%m-%Y")
v["h"] = pd.to_datetime(v.order_time, format="%H:%M:%S").dt.hour
v["dow"] = v.date.dt.dayofweek + 1
R = v.total_price.sum()
O = v.order_id.nunique()
TD = v.date.nunique()
rows = []


def check(name, a, b, fmt="{:,.1f}"):
    rows.append((name, fmt.format(a), fmt.format(b), "OK" if abs(a - b) < 0.051 else "MISMATCH"))


# Headline
check("Revenue", q("SELECT revenue FROM vw_headline"), R, "{:,.2f}")
check("Orders", q("SELECT orders FROM vw_headline"), O, "{:,.0f}")
check("Pizzas sold", q("SELECT pizzas_sold FROM vw_headline"), v.quantity.sum(), "{:,.0f}")
check("Average order value", q("SELECT avg_order_value FROM vw_headline"), round(R / O, 2), "{:.2f}")
check("Pizzas per order", q("SELECT pizzas_per_order FROM vw_headline"), round(v.quantity.sum() / O, 2), "{:.2f}")
check("Trading days", q("SELECT trading_days FROM vw_headline"), TD, "{:.0f}")
check("Orders per trading day", q("SELECT orders_per_day FROM vw_headline"), O / TD)
check("Days with no orders", q("SELECT COUNT(*) FROM vw_closed_days"), 365 - TD, "{:.0f}")
closed = set(pd.date_range("2015-01-01", "2015-12-31").date) - set(v.date.dt.date)
check("No order days that are October Mondays", 4,
      sum(1 for d in closed if d.month == 10 and d.weekday() == 0), "{:.0f}")

# Size
for s, lab in (("L", "Large"), ("S", "Small")):
    sub = v[v.pizza_size == s]
    check(f"{lab} share of pizzas %", 100 * q(f"SELECT share_of_pizzas FROM vw_size WHERE pizza_size='{s}'"),
          100 * sub.quantity.sum() / v.quantity.sum())
    check(f"{lab} share of revenue %", 100 * q(f"SELECT share_of_revenue FROM vw_size WHERE pizza_size='{s}'"),
          100 * sub.total_price.sum() / R)
big = v[v.pizza_size.isin(["XL", "XXL"])]
check("XL and XXL share of pizzas %", 100 * q("SELECT SUM(share_of_pizzas) FROM vw_size WHERE size_order >= 4"),
      100 * big.quantity.sum() / v.quantity.sum())
check("XL and XXL offered only on The Greek", 1, big.pizza_name.nunique(), "{:.0f}")

# Menu benchmarks
t = v.groupby("pizza_name").agg(sold=("quantity", "sum"), rev=("total_price", "sum"), cat=("pizza_category", "first"))
t["avg"] = (t.rev / t.sold).round(2)
ms, mp = t.sold.median(), t.avg.median()
check("Median pizzas sold per type", q("SELECT MAX(med_sold) FROM vw_menu_matrix"), ms, "{:,.1f}")
check("Median average price", q("SELECT MAX(med_price) FROM vw_menu_matrix"), mp, "{:.2f}")
above = t[(t.sold >= ms) & (t.avg >= mp)]
below = t[(t.sold < ms) & (t.avg < mp)]
check("Types above both benchmarks", q("SELECT COUNT(*) FROM vw_menu_matrix WHERE menu_group='Above both'"), len(above), "{:.0f}")
check("Above both share of revenue %", 100 * q("SELECT SUM(revenue) FROM vw_menu_matrix WHERE menu_group='Above both'") / R,
      100 * above.rev.sum() / R)
check("Types below both benchmarks", q("SELECT COUNT(*) FROM vw_menu_matrix WHERE menu_group='Below both'"), len(below), "{:.0f}")
check("Below both share of revenue %", 100 * q("SELECT SUM(revenue) FROM vw_menu_matrix WHERE menu_group='Below both'") / R,
      100 * below.rev.sum() / R)

# Category: revenue per pizza type
for c in ("Chicken", "Veggie"):
    sub = t[t.cat == c]
    check(f"{c} revenue per type", q(f"SELECT revenue / pizza_types FROM vw_category WHERE category='{c}'"),
          sub.rev.sum() / len(sub), "{:,.2f}")
check("Classic share of pizzas %", 100 * q("SELECT share_of_pizzas FROM vw_category WHERE category='Classic'"),
      100 * v[v.pizza_category == "Classic"].quantity.sum() / v.quantity.sum())

# Pizza types
for nm in ("The Thai Chicken Pizza", "The Brie Carre Pizza"):
    check(f"{nm} revenue", q(f"SELECT revenue FROM vw_pizza_type WHERE pizza_name='{nm}'"), t.loc[nm, "rev"], "{:,.2f}")
check("Brie Carre pizzas sold", q("SELECT pizzas_sold FROM vw_pizza_type WHERE pizza_name='The Brie Carre Pizza'"),
      t.loc["The Brie Carre Pizza", "sold"], "{:.0f}")
check("Brie Carre sizes offered", q("SELECT sizes_offered FROM vw_pizza_type WHERE pizza_name='The Brie Carre Pizza'"),
      v[v.pizza_name == "The Brie Carre Pizza"].pizza_size.nunique(), "{:.0f}")
top5 = t.sort_values(["sold"], ascending=False).head(5)
for nm in top5.index:
    check(f"{nm} pizzas sold", q(f"SELECT pizzas_sold FROM vw_pizza_type WHERE pizza_name='{nm}' AND volume_rank <= 5"),
          top5.loc[nm, "sold"], "{:.0f}")

smalls = v[v.pizza_size == "S"].groupby("pizza_name").unit_price.max().sort_values(ascending=False)
check("Brie Carre small price", q("SELECT price FROM dim_pizza WHERE pizza_name='The Brie Carre Pizza'"), smalls.iloc[0], "{:.2f}")
check("Next highest small price", q("SELECT MAX(price) FROM dim_pizza WHERE pizza_size='S' AND pizza_name<>'The Brie Carre Pizza'"),
      smalls.iloc[1], "{:.2f}")
check("Veggie types among the seven below both", q("SELECT COUNT(*) FROM vw_menu_matrix WHERE menu_group='Below both' AND category='Veggie'"),
      (below.cat == "Veggie").sum(), "{:.0f}")
check("Top three earners are chicken", 3, (t.sort_values("rev", ascending=False).head(3).cat == "Chicken").sum(), "{:.0f}")

# Order size
b = v.groupby("order_id").agg(n=("quantity", "sum"), s=("total_price", "sum"))
check("Single pizza orders %", 100 * q("SELECT share_of_orders FROM vw_basket_size WHERE basket='1'"), 100 * (b.n == 1).mean())
check("Single pizza orders share of revenue %", 100 * q("SELECT share_of_revenue FROM vw_basket_size WHERE basket='1'"),
      100 * b[b.n == 1].s.sum() / R)
check("4+ pizza orders %", 100 * q("SELECT share_of_orders FROM vw_basket_size WHERE basket='4 or more'"), 100 * (b.n >= 4).mean())
check("4+ pizza orders share of revenue %", 100 * q("SELECT share_of_revenue FROM vw_basket_size WHERE basket='4 or more'"),
      100 * b[b.n >= 4].s.sum() / R)

# Price bands
band = pd.cut(v.unit_price, [0, 14.999, 19.999, 100], labels=["lo", "mid", "hi"])
check("$20 and over share of pizzas %", 100 * q("SELECT SUM(quantity) FILTER (WHERE unit_price >= 20) * 1.0 / SUM(quantity) FROM fact_order_line"),
      100 * v[band == "hi"].quantity.sum() / v.quantity.sum())
check("$20 and over share of revenue %", 100 * q("SELECT SUM(line_revenue) FILTER (WHERE unit_price >= 20) / SUM(line_revenue) FROM fact_order_line"),
      100 * v[band == "hi"].total_price.sum() / R)
check("$15 to $19.99 share of pizzas %", 100 * q("SELECT SUM(quantity) FILTER (WHERE unit_price >= 15 AND unit_price < 20) * 1.0 / SUM(quantity) FROM fact_order_line"),
      100 * v[band == "mid"].quantity.sum() / v.quantity.sum())
check("Under $15 share of pizzas %", 100 * q("SELECT SUM(quantity) FILTER (WHERE unit_price < 15) * 1.0 / SUM(quantity) FROM fact_order_line"),
      100 * v[band == "lo"].quantity.sum() / v.quantity.sum())
check("Under $15 share of revenue %", 100 * q("SELECT SUM(line_revenue) FILTER (WHERE unit_price < 15) / SUM(line_revenue) FROM fact_order_line"),
      100 * v[band == "lo"].total_price.sum() / R)

# When: months, weekdays, hours
oo = v.drop_duplicates("order_id")
for m in (7, 12):
    sub = oo[oo.date.dt.month == m]
    check(f"Orders per trading day, month {m}", q(f"SELECT orders_per_day FROM vw_monthly WHERE month_no={m}"),
          round(len(sub) / v[v.date.dt.month == m].date.nunique(), 1))
for dn, d in (("Friday", 5), ("Sunday", 7)):
    nd = v[v.dow == d].date.nunique()
    check(f"{dn} orders per trading day", q(f"SELECT orders_per_day FROM vw_orders_by_day WHERE day_of_week={d}"),
          round(oo[oo.dow == d].order_id.nunique() / nd, 1))
    check(f"{dn} revenue per trading day", q(f"SELECT revenue_per_day FROM vw_orders_by_day WHERE day_of_week={d}"),
          v[v.dow == d].total_price.sum() / nd, "{:,.2f}")
for h in (12, 18):
    check(f"Orders at {h}:00", q(f"SELECT orders FROM vw_orders_by_hour WHERE hour_key={h}"), (oo.h == h).sum(), "{:,.0f}")
check("Dinner share of orders %", 100 * q("SELECT SUM(share_of_orders) FROM vw_orders_by_hour WHERE daypart='Dinner'"),
      100 * oo.h.between(17, 20).mean())
check("Lunch share of orders %", 100 * q("SELECT SUM(share_of_orders) FROM vw_orders_by_hour WHERE daypart='Lunch'"),
      100 * oo.h.between(11, 13).mean())
ev = oo[oo.h >= 19]
fri_n = v[v.dow == 5].date.nunique()
mt_n = v[v.dow <= 4].date.nunique()
check("Friday orders after 7 p.m. per day", q("SELECT SUM(orders_per_day) FROM vw_weekday_hour WHERE day_of_week=5 AND hour_key>=19"),
      (ev.dow == 5).sum() / fri_n)
check("Mon to Thu orders after 7 p.m. per day",
      q("SELECT SUM(orders) * 1.0 / (SELECT COUNT(*) FROM dim_date WHERE is_trading_day AND day_of_week<=4) FROM vw_weekday_hour WHERE day_of_week<=4 AND hour_key>=19"),
      (ev.dow <= 4).sum() / mt_n)

check("Menu items (pizza and size)", q("SELECT COUNT(*) FROM dim_pizza"), v.pizza_name_id.nunique(), "{:.0f}")
check("Noon orders, Mon to Fri, per day (min)", q("SELECT MIN(orders_per_day) FROM vw_weekday_hour WHERE day_of_week<=5 AND hour_key=12"),
      min((oo[(oo.dow == d) & (oo.h == 12)].shape[0] / v[v.dow == d].date.nunique()) for d in range(1, 6)), "{:.2f}")

# Sales overview and best and worst sellers
for dn, d, n in (("Friday", 5, 3538), ("Sunday", 7, 2624)):
    check(f"{dn} total orders", q(f"SELECT orders FROM vw_orders_by_day WHERE day_of_week={d}"), (oo.dow == d).sum(), "{:,.0f}")
mo = oo.groupby(oo.date.dt.month).size()
check("July orders (highest month)", q("SELECT MAX(orders) FROM vw_monthly"), mo.max(), "{:,.0f}")
check("October orders (lowest month)", q("SELECT orders FROM vw_monthly WHERE month_no=10"), mo.min(), "{:,.0f}")
check("October is the lowest month", 10, mo.idxmin(), "{:.0f}")
mpd = (mo / v.groupby(v.date.dt.month).date.nunique()).round(1).sort_values(ascending=False)
check("October orders per trading day", q("SELECT orders_per_day FROM vw_monthly WHERE month_no=10"), mpd.loc[10])
check("October is second on orders per trading day", 10, mpd.index[1], "{:.0f}")
for c in ("Classic", "Supreme", "Chicken", "Veggie"):
    check(f"{c} share of revenue %", 100 * q(f"SELECT share_of_revenue FROM vw_category WHERE category='{c}'"),
          100 * v[v.pizza_category == c].total_price.sum() / R)
check("Classic pizzas sold", q("SELECT pizzas_sold FROM vw_category WHERE category='Classic'"),
      v[v.pizza_category == "Classic"].quantity.sum(), "{:,.0f}")
cp = v.groupby("pizza_category").apply(lambda d: d.total_price.sum() / d.quantity.sum()).round(2)
check("Classic average price", q("SELECT avg_price FROM vw_category WHERE category='Classic'"), cp["Classic"], "{:.2f}")
check("Classic has the lowest average price", 1, int(cp.idxmin() == "Classic"), "{:.0f}")
check("Medium share of revenue %", 100 * q("SELECT share_of_revenue FROM vw_size WHERE pizza_size='M'"),
      100 * v[v.pizza_size == "M"].total_price.sum() / R)
check("XL and XXL share of revenue %", 100 * q("SELECT SUM(share_of_revenue) FROM vw_size WHERE size_order >= 4"),
      100 * big.total_price.sum() / R)
t["orders"] = v.groupby("pizza_name").order_id.nunique()
for nm in ("The Classic Deluxe Pizza", "The Hawaiian Pizza", "The Pepperoni Pizza", "The Brie Carre Pizza"):
    check(f"{nm} orders", q(f"SELECT orders FROM vw_pizza_type WHERE pizza_name='{nm}'"), t.loc[nm, "orders"], "{:,.0f}")
for nm in ("The Barbecue Chicken Pizza", "The California Chicken Pizza", "The Green Garden Pizza"):
    check(f"{nm} revenue", q(f"SELECT revenue FROM vw_pizza_type WHERE pizza_name='{nm}'"), t.loc[nm, "rev"], "{:,.2f}")
check("Mediterranean pizzas sold", q("SELECT pizzas_sold FROM vw_pizza_type WHERE pizza_name='The Mediterranean Pizza'"),
      t.loc["The Mediterranean Pizza", "sold"], "{:,.0f}")
for nm in ("The Hawaiian Pizza", "The Pepperoni Pizza"):
    check(f"{nm} average price", q(f"SELECT avg_price FROM vw_pizza_type WHERE pizza_name='{nm}'"), t.loc[nm, "avg"], "{:.2f}")
tops = [set(t.sort_values(c, ascending=False).head(5).index) for c in ("rev", "sold", "orders")]
bots = [set(t.sort_values(c).head(5).index) for c in ("rev", "sold", "orders")]
check("In every top five: Classic Deluxe, Barbecue Chicken, Thai Chicken", 1,
      int(set.intersection(*tops) == {"The Classic Deluxe Pizza", "The Barbecue Chicken Pizza", "The Thai Chicken Pizza"}), "{:.0f}")
check("In every bottom five: Brie Carre, Mediterranean, Spinach Supreme", 1,
      int(set.intersection(*bots) == {"The Brie Carre Pizza", "The Mediterranean Pizza", "The Spinach Supreme Pizza"}), "{:.0f}")
check("Brie Carre last on all three measures", 3,
      sum(t.sort_values(c).index[0] == "The Brie Carre Pizza" for c in ("rev", "sold", "orders")), "{:.0f}")

# Fuller stories
top5r = t.sort_values("rev", ascending=False).head(5)
bot5r = t.sort_values("rev").head(5)
check("Top five by revenue, share of revenue %", 100 * q("SELECT SUM(share_of_revenue) FROM vw_pizza_type WHERE revenue_rank <= 5"),
      100 * top5r.rev.sum() / R)
check("Bottom five by revenue, share of revenue %", 100 * q("SELECT SUM(revenue) FROM (SELECT revenue FROM vw_pizza_type ORDER BY revenue LIMIT 5)") / R,
      100 * bot5r.rev.sum() / R)
check("Bottom five by revenue are all Veggie or Supreme", 5, bot5r.cat.isin(["Veggie", "Supreme"]).sum(), "{:.0f}")
check("Spicy Italian is the only Supreme in the top five by revenue", 1, (top5r.cat == "Supreme").sum(), "{:.0f}")
top5q = t.sort_values("sold", ascending=False).head(5)
check("Top five by pizzas sold, total", q("SELECT SUM(pizzas_sold) FROM vw_pizza_type WHERE volume_rank <= 5"), top5q.sold.sum(), "{:,.0f}")
check("Top five by pizzas sold, share %", 100 * q("SELECT SUM(pizzas_sold) FROM vw_pizza_type WHERE volume_rank <= 5") / v.quantity.sum(),
      100 * top5q.sold.sum() / v.quantity.sum())
check("Classic pizzas in top five by pizzas sold", 3, (top5q.cat == "Classic").sum(), "{:.0f}")
check("Those three Classics average under $16", 3, (top5q[top5q.cat == "Classic"].avg < 16).sum(), "{:.0f}")
for nm in ("The Calabrese Pizza", "The Soppressata Pizza"):
    check(f"{nm} average price above $17", 1, int(t.loc[nm, "avg"] > 17), "{:.0f}")
    check(f"{nm} not in bottom five by revenue", 1, int(nm not in bot5r.index), "{:.0f}")
check("Classic Deluxe share of orders %", 100 * q("SELECT orders FROM vw_pizza_type WHERE pizza_name='The Classic Deluxe Pizza'") / O,
      100 * t.loc["The Classic Deluxe Pizza", "orders"] / O)
check("Brie Carre share of orders %", 100 * q("SELECT orders FROM vw_pizza_type WHERE pizza_name='The Brie Carre Pizza'") / O,
      100 * t.loc["The Brie Carre Pizza", "orders"] / O)
for sz in ("L", "S"):
    check(f"Average price {sz}", q(f"SELECT avg_price FROM vw_size WHERE pizza_size='{sz}'"),
          round(v[v.pizza_size == sz].total_price.sum() / v[v.pizza_size == sz].quantity.sum(), 2), "{:.2f}")
dorders = oo.groupby("dow").size().sort_values(ascending=False)
check("Thursday second busiest day by orders", 4, dorders.index[1], "{:.0f}")
check("Thursday orders", q("SELECT orders FROM vw_orders_by_day WHERE day_of_week=4"), dorders.loc[4], "{:,.0f}")
for h in (14, 15):
    check(f"Orders at {h}:00", q(f"SELECT orders FROM vw_orders_by_hour WHERE hour_key={h}"), (oo.h == h).sum(), "{:,.0f}")
cs = v.groupby("pizza_category").quantity.sum()
check("Chicken sold the fewest pizzas", 1, int(cs.idxmin() == "Chicken"), "{:.0f}")
check("Chicken has the highest average price", 1, int(cp.idxmax() == "Chicken"), "{:.0f}")
check("Chicken average price", q("SELECT avg_price FROM vw_category WHERE category='Chicken'"), cp["Chicken"], "{:.2f}")

out = pd.DataFrame(rows, columns=["figure", "sql_view", "pandas_raw", "status"])
print(out.to_string(index=False))
bad = (out.status != "OK").sum()
print(f"\n{len(out) - bad} of {len(out)} figures match")
sys.exit(1 if bad else 0)
