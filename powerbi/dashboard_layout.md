# Power BI dashboard layout

Canvas 1280 × 720, theme `theme_pizza.json`. A light grey band runs across the top with the title and six KPI cards (mustard bar on the left; brick when the card flags a problem). Each visual sits in its own box with the finding as the title and the story in a tinted strip along the bottom.

## Page 1: Sales overview

| Zone | Position (x, y, w, h) | Visual | Content |
|---|---|---|---|
| Top band | 0, 0, 1280, 150 | Text | Title and one paragraph summary |
| KPI rail | 20, 160, 220, 545 | 6 cards stacked | Revenue, Average Order Value, Pizzas Sold, Orders, Pizzas per Order, Days with No Orders (brick) |
| Row 1 | y 160, h 175, w 500 at x 254 / 766 | Column, line | Orders by weekday (daily trend); Orders by month (monthly trend) |
| Row 2 | y 345, h 175, w 500 at x 254 / 766 | Donut, donut | Share of Revenue by category; Share of Revenue by size |
| Row 3 | y 530, h 175, w 500 at x 254 / 766 | Bar, area | Pizzas Sold by category with Average Price; Orders by hour |

## Page 2: Best and worst sellers

| Zone | Position (x, y, w, h) | Visual | Content |
|---|---|---|---|
| Top band | 0, 0, 1280, 200 | Text + 3 cards | Best seller by revenue, most ordered pizza, weakest seller (brick) |
| Rows | y 215 / 380 / 545, h 155, w 610 at x 20 / 650 | Bar (Top N = 5) | Top 5 and Bottom 5 pizza types by Revenue, by Pizzas Sold, by Orders |
| Slicers | collapsible right panel | Month, Category, Size |
