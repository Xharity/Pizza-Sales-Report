# Pizza Sales Performance (2015)

**Charity Umoh, Business Analyst | Business Intelligence**

A full year of sales for a pizza restaurant: $817,860 in revenue from 21,350 orders. I used SQL to answer the questions an owner actually asks: **when do we make our money, what sells, and what is taking up space on the menu?**

![Revenue by hour](images/revenue_by_hour.png)

---

## The short answer

The business runs on two rushes. Lunch and early dinner bring in 48% of revenue in just four hours a day, and Friday is the strongest day by far. Large pizzas carry the menu, while XL and XXL sizes and a handful of slow pizzas add complexity for very little return.

## Headline numbers

| Revenue | Orders | Pizzas sold | Average order value | Pizzas per order |
|---|---|---|---|---|
| $817,860 | 21,350 | 49,574 | $38.31 | 2.32 |

## Key findings

**1. Four hours make almost half the money.**
12:00 to 13:59 brings in 26.7% of revenue, and 17:00 to 18:59 another 21.4%. Before 11:00 and from 22:00 onwards, sales are close to zero (about 3% combined).

**2. Friday is 40% busier than Sunday.**
Friday averages 70.8 orders per trading day against 50.5 on Sunday. Thursday (62.3) and Saturday (60.7) are the next strongest.

**3. Large pizzas carry the business.**
Large is 45.9% of revenue, medium 30.5% and small 21.8%. XL and XXL together are only 1.8%, with just 28 XXL pizzas sold in the whole year.

**4. Chicken pizzas are the top earners.**
The Thai Chicken, Barbecue Chicken and California Chicken pizzas are the top three by revenue, each above 5%. The top five pizzas bring in 24.5% of revenue between them.

**5. The bottom five earn less than 9% combined.**
The Brie Carre is the weakest at 1.4% of revenue and is only sold in one size. The Green Garden, Spinach Supreme, Mediterranean and Spinach Pesto each sit below 2%.

**6. Demand is steady across the year.**
Every month sits between 7.8% and 8.9% of revenue. July is the strongest month, and September and October the weakest. There is no big seasonal swing to plan around.

## What I would recommend

These are proposals for discussion, based on what the data shows.

1. **Staff and prep around the two rushes.** Put the most people and dough on 12:00 to 13:59 and 17:00 to 18:59, and on Fridays. Review whether opening before 11:00 is worth the cost.
2. **Drop or rethink XXL.** 28 sales in a year does not justify the extra boxes, prep and menu space.
3. **Review the bottom five pizzas.** Remove, rework or bundle them. Start with the Brie Carre.
4. **Lift order value on quiet days.** A Sunday and Tuesday bundle (for example a large chicken pizza plus a side) could pull orders toward the weaker days.

## Dashboard

![Dashboard](https://github.com/Xharity/Pizza-Sales-Report/assets/173803485/4421aaa6-c329-47df-8002-814f50a031ee)

## How I built it

| Step | What I did |
|---|---|
| Data | 48,620 order lines from 1 January to 31 December 2015: order date and time, pizza, size, category, quantity and price. |
| Checks | No blank values. Every line reconciles (quantity × unit price = total price). |
| SQL | SQL Server queries for KPIs, hourly and weekday patterns, size and category mix, and top and bottom pizzas. All queries are in [`sql/pizza_analysis.sql`](sql/pizza_analysis.sql). |
| Power BI | KPI cards, daily and monthly order trends, category and size mix, best and worst sellers. |

**Method note.** Weekday comparisons use orders per trading day, not total orders, because some weekdays had more closed days than others in 2015.

---

**Tools:** SQL Server, Power BI, Excel

[Connect with me on LinkedIn](https://www.linkedin.com/in/umoh-charity-7065a5105/)
