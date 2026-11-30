"""
Twelve dashboard charts (sales overview, best and worst sellers) drawn from the SQL views. Output: images/dashboard/*.png
Palette: mustard (core), charcoal (emphasis), light mustard and grey (tones), brick (problems only).
Font: Archivo.
"""
from __future__ import annotations

import calendar
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "images" / "dashboard"
OUT.mkdir(parents=True, exist_ok=True)
for f in (ROOT / "assets" / "fonts").glob("*.ttf"):
    font_manager.fontManager.addfont(str(f))
con = duckdb.connect(str(ROOT / "data" / "pizza.duckdb"), read_only=True)

MUST, LIGHT, CHAR, GREY, BRICK, INK = "#C98A12", "#EDD39C", "#2E3238", "#C3C7CE", "#B5432A", "#23262B"
FAMILY = font_manager.FontProperties(fname=str(ROOT / "assets" / "fonts" / "Archivo-400.ttf")).get_name()
plt.rcParams.update({"font.family": [FAMILY, "DejaVu Sans"], "font.size": 10, "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})
FIG1 = (5.6, 2.15)   # page 1 boxes
FIGD = (5.6, 2.5)    # page 1 donuts, a little taller so the ring is bigger
FIG2 = (7.2, 1.85)   # page 2 boxes


def q(sql):
    return con.execute(sql).df()


def spines(ax, keep=()):
    """Hide the frame. Bars carry their own labels, so no axis line runs past the data."""
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=180, facecolor="white")
    plt.close(fig)


def legend(ax, colors, labels, **kw):
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in colors], labels=labels, frameon=False,
              fontsize=8, **kw)


def paired_columns(labels, a, b, a_lab, b_lab, name, ymax, leg_loc="upper left"):
    fig, ax = plt.subplots(figsize=FIG)
    x = np.arange(len(labels))
    ax.bar(x - 0.19, 100 * a, 0.36, color=LIGHT)
    ax.bar(x + 0.19, 100 * b, 0.36, color=MUST)
    for i in range(len(labels)):
        ax.text(i - 0.19, 100 * a[i] + 1, f"{100 * a[i]:.0f}%", ha="center", fontsize=8.8)
        ax.text(i + 0.19, 100 * b[i] + 1, f"{100 * b[i]:.0f}%", ha="center", fontsize=8.8, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(0, ymax)
    ax.set_yticks([])
    spines(ax)
    legend(ax, [LIGHT, MUST], [a_lab, b_lab], loc=leg_loc)
    save(fig, name)



SHORT = lambda n: n.replace("The ", "").replace(" Pizza", "")  # noqa: E731


def donut(labels, values, colors, centre, name, legend_x=0.56):
    fig = plt.figure(figsize=FIGD)
    ax = fig.add_axes([0.02, 0.0, 0.5, 1.0])
    w, _ = ax.pie(values, colors=colors, startangle=90, counterclock=False, radius=1.0,
                  wedgeprops=dict(width=0.42, edgecolor="white", linewidth=1.6))
    for wedge, v, c in zip(w, values, colors):
        if v < 0.04:
            continue
        ang = np.deg2rad((wedge.theta1 + wedge.theta2) / 2)
        dark = c in (CHAR, MUST)
        ax.text(0.79 * np.cos(ang), 0.79 * np.sin(ang), f"{100 * v:.0f}%", ha="center", va="center",
                fontsize=9.5, fontweight="bold", color="white" if dark else INK)
    ax.text(0, 0.07, centre[0], ha="center", va="center", fontsize=12.5, fontweight="bold")
    ax.text(0, -0.17, centre[1], ha="center", va="center", fontsize=8.3)
    ax.set_xlim(-1.02, 1.02)
    ax.set_ylim(-1.02, 1.02)
    ax.set_aspect("equal")
    lab = [f"{l}   {100 * v:.1f}%" for l, v in zip(labels, values)]
    fig.legend(w, lab, frameon=False, fontsize=10, loc="center left", bbox_to_anchor=(legend_x, 0.5),
               handlelength=1.1, handleheight=1.1, labelspacing=0.9)
    fig.savefig(OUT / name, dpi=180, facecolor="white")
    plt.close(fig)


# ============================ Page 1: sales overview ============================
# 1. Daily trend: orders by weekday
df = q("SELECT day_name, orders FROM vw_orders_by_day ORDER BY day_of_week")
fig, ax = plt.subplots(figsize=FIG1)
cols = [CHAR if d == "Friday" else BRICK if d == "Sunday" else MUST for d in df.day_name]
ax.bar(df.day_name.str[:3], df.orders, color=cols, width=0.6)
for i, v in enumerate(df.orders):
    ax.text(i, v + 50, f"{v:,}", ha="center", fontsize=8.8, fontweight="bold" if i in (4, 6) else "normal")
ax.set_ylim(0, 4100)
ax.set_yticks([])
spines(ax)
save(fig, "01_weekday.png")

# 2. Monthly trend: orders by month, line
df = q("SELECT month_no, month_name, orders, orders_per_day FROM vw_monthly ORDER BY month_no")
fig, ax = plt.subplots(figsize=FIG1)
ax.plot(df.month_no, df.orders, color=MUST, lw=2.2, marker="o", ms=4.5, zorder=3)
for r in df.itertuples():
    hi = r.month_name in ("Jul", "Oct")
    ax.scatter([r.month_no], [r.orders], s=46 if hi else 0, color=CHAR if r.month_name == "Jul" else BRICK, zorder=4)
    ax.text(r.month_no, r.orders + (28 if r.month_name != "Oct" else -70), f"{r.orders:,}", ha="center", fontsize=7.6,
            fontweight="bold" if hi else "normal", color=BRICK if r.month_name == "Oct" else INK)
ax.set_xticks(df.month_no)
ax.set_xticklabels(df.month_name, fontsize=8)
ax.set_ylim(1500, 2010)
ax.set_yticks([])
ax.set_xlim(0.6, 12.4)
spines(ax)
save(fig, "02_month.png")

# 3. Share of revenue by category (donut)
df = q("SELECT category, share_of_revenue FROM vw_category ORDER BY revenue DESC")
donut(df.category, df.share_of_revenue.values, [CHAR, MUST, LIGHT, GREY], ("$817,860", "revenue 2015"), "03_category_share.png", legend_x=0.62)

# 4. Share of revenue by size (donut)
df = q("SELECT pizza_size, share_of_revenue FROM vw_size ORDER BY size_order")
names = {"S": "Small", "M": "Medium", "L": "Large", "XL": "XL", "XXL": "XXL"}
order = [2, 1, 0, 3, 4]
donut([names[df.pizza_size[i]] for i in order], df.share_of_revenue.values[order], [CHAR, MUST, LIGHT, GREY, "#8E939B"],
      ("49,574", "pizzas sold"), "04_size_share.png")

# 5. Pizzas sold by category, with average price
df = q("SELECT category, pizzas_sold, avg_price, pizza_types FROM vw_category ORDER BY pizzas_sold")
fig, ax = plt.subplots(figsize=FIG1)
y = np.arange(len(df))
ax.barh(y, df.pizzas_sold, color=[CHAR if c == "Classic" else MUST for c in df.category], height=0.6)
for yy, r in zip(y, df.itertuples()):
    ax.text(r.pizzas_sold + 150, yy, f"{r.pizzas_sold:,.0f}   avg ${r.avg_price:.2f}", va="center", fontsize=8.8)
ax.set_yticks(y)
ax.set_yticklabels(df.category, fontsize=9.5)
ax.set_xlim(0, 20500)
ax.set_xticks([])
spines(ax, ("left",))
save(fig, "05_category_sold.png")

# 6. Orders by hour, area
df = q("SELECT hour_key, orders FROM vw_orders_by_hour WHERE hour_key BETWEEN 11 AND 23 ORDER BY hour_key")
fig, ax = plt.subplots(figsize=FIG1)
ax.fill_between(df.hour_key, df.orders, color=LIGHT, alpha=0.9)
ax.plot(df.hour_key, df.orders, color=MUST, lw=2)
for h, lab in ((12, "Noon"), (18, "6 p.m.")):
    v = int(df[df.hour_key == h].orders.iloc[0])
    ax.scatter([h], [v], s=40, color=CHAR, zorder=4)
    ax.text(h, v + 120, f"{lab}  {v:,}", ha="center", fontsize=8.6, fontweight="bold")
ax.set_xticks(range(11, 24, 2))
ax.set_xticklabels([f"{h}:00" for h in range(11, 24, 2)], fontsize=8)
ax.set_xlim(10.7, 23.3)
ax.set_ylim(0, 2950)
ax.set_yticks([])
spines(ax)
save(fig, "06_hour.png")

# ============================ Page 2: best and worst sellers ============================
def ranked(col, fmt, name, top):
    df = q(f"SELECT pizza_name, {col} AS v FROM vw_pizza_type ORDER BY {col} {'DESC' if top else 'ASC'} LIMIT 5")
    df = df.iloc[::-1]
    fig, ax = plt.subplots(figsize=FIG2)
    y = np.arange(len(df))
    ax.barh(y, df.v, color=CHAR if top else BRICK, height=0.64)
    xmax = df.v.max() * 1.13   # each chart uses its own scale so the bars fill the box
    for yy, r in zip(y, df.itertuples()):
        ax.text(r.v + xmax * 0.01, yy, fmt(r.v), va="center", fontsize=8.8)
    ax.set_yticks(y)
    ax.set_yticklabels([SHORT(n) for n in df.pizza_name], fontsize=9)
    ax.set_xlim(0, xmax)
    ax.set_xticks([])
    spines(ax, ("left",))
    save(fig, name)


money = lambda v: f"${int(v + 0.5):,}"  # noqa: E731
count = lambda v: f"{v:,.0f}"  # noqa: E731
ranked("revenue", money, "07_top_revenue.png", True)
ranked("revenue", money, "08_bottom_revenue.png", False)
ranked("pizzas_sold", count, "09_top_quantity.png", True)
ranked("pizzas_sold", count, "10_bottom_quantity.png", False)
ranked("orders", count, "11_top_orders.png", True)
ranked("orders", count, "12_bottom_orders.png", False)
print("12 charts written")
