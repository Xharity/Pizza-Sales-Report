# Pizza Sales Analytics

**Charity Umoh, Business Analyst | Business Intelligence**

A full year review of **21,350 pizza orders** ($817,860) from 2015. I modelled the order lines as a star schema, answered each question with SQL, reconciled every reported figure in Python, and wrote it up as a three page brief for the owner, delivered as an editable PowerPoint file.

**The questions:** what the business sells and when, which categories and sizes earn the revenue, and which pizzas are the best and worst sellers.

![Executive brief, page 1](images/brief_page1.png)

[Download the full brief (PowerPoint, editable)](report/executive_brief.pptx)

---

## What the data shows

**Sales overview**

| Visual | Finding | Evidence |
|---|---|---|
| Daily trend | Friday took the most orders, Sunday the fewest | 3,538 against 2,624; most of Friday's lead came after 7 p.m. |
| Monthly trend | July was the busiest month; October's low hides closed days | July 1,935 orders; October 1,646, but four of its Mondays had no orders, so per trading day it ranked second |
| Sales by category | Revenue was spread evenly across the four categories | Classic 27%, Supreme 25%, Chicken 24%, Veggie 24%; Chicken earned the most per pizza type, $32,653 |
| Sales by size | Large pizzas earned 46% of revenue | Medium 30%, Small 22%; XL and XXL (only on The Greek) 2% |
| Pizzas sold by category | Classic sold the most pizzas at the lowest average price | 14,888 pizzas at $14.78 |
| Orders by hour | Lunch peaked at noon and dinner at 6 p.m. | 2,520 and 2,399 orders; dinner 39% of orders, lunch 29% |

**Best and worst sellers**

| Measure | Top 5 | Bottom 5 |
|---|---|---|
| Revenue | Chicken pizzas took the top three places (Thai Chicken $43,434) | Brie Carre earned the least, $11,589; sold only as a small at $23.65 |
| Pizzas sold | Classic Deluxe 2,453; the top five within 82 of each other | Brie Carre 490, about half the next lowest (934) |
| Orders | Classic Deluxe on 2,329 orders | Brie Carre, Mediterranean and Spinach Supreme sit in the bottom five on every measure |

## Proposed actions

1. **Review Brie Carre, Mediterranean and Spinach Supreme** using ingredient cost and contribution before changing the recipe, price or menu placement.
2. **Test a second size or a lower price for Brie Carre**, and compare with the 490 pizzas sold in 2015.
3. **Keep large pizzas at the centre of offers**, and track average order value when an offer runs.
4. **Test featuring a Chicken pizza alongside Classic offers**, and track revenue per order.
5. **Compare Friday evening staffing with orders by hour**, and check kitchen and delivery capacity for the peak.
6. **Confirm whether the seven no order days were closures or till data gaps**, and record closures so daily averages stay accurate.

![Executive brief, page 2: best and worst sellers](images/brief_page2.png)

![Executive brief, page 3: findings, actions and data model](images/brief_page3.png)

---

## How I built it

| Layer | What it does | Files |
|---|---|---|
| **Database** | Star schema in DuckDB: `fact_order_line` (48,620 rows) with `dim_pizza` (91 pizza and size items), `dim_date` (every day of 2015, with a trading day flag) and `dim_hour` | [`sql/01_create_schema.sql`](sql/01_create_schema.sql), [`sql/02_load_from_staging.sql`](sql/02_load_from_staging.sql) |
| **SQL** | 11 views, one per question, using CTEs and window functions (`RANK`, `MEDIAN`, `SUM() OVER`, `FILTER`) | [`sql/03_analysis_views.sql`](sql/03_analysis_views.sql) |
| **Data quality** | 8 checks: 6 blocking (row counts, duplicates, price and revenue reconciliation, dates), 2 flags | [`sql/04_data_quality_checks.sql`](sql/04_data_quality_checks.sql) |
| **Python** | Build pipeline, 89 figure reconciliation, charts, data model diagram, brief (HTML preview and PowerPoint) | [`python/`](python/) |
| **Power BI** | Model export, DAX measures, theme and layout | [`powerbi/`](powerbi/) |

![Data model](images/model_pizza.png)

### Run it

```bash
pip install duckdb pandas matplotlib playwright
cd python
python build_database.py      # builds data/pizza.duckdb, runs quality checks, exports data/model/*.csv
python validate_findings.py   # 89 figures; exits 1 on any mismatch
python make_charts.py
python draw_data_model.py     # Power BI model view style, needs Playwright + Chrome
python build_brief.py         # HTML preview + report/brief_content.json
python render_brief.py        # page images for this README
node build_pptx.js            # report/executive_brief.pptx (needs pptxgenjs and sharp)
```

### Data notes

- Orders for a pizza type count each order once, however many of that pizza it contains.
- Orders per day divide by trading days, days with at least one order: 358 of 365 in 2015.
- Lunch is orders placed from 11 a.m. to 2 p.m.; dinner from 5 p.m. to 9 p.m.
- The source is clean: every line's revenue equals quantity times price, and each pizza code has one price all year.
