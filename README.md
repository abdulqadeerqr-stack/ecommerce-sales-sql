# E-commerce sales analysis with SQL

Eight SQL queries on a year of real orders from a UK online gift shop: 541,909 raw rows, December 2010 to December 2011.

## What the data shows

- Net revenue was £9.77 million after £476,000 of cancellations (4.6% of gross).
- The top 10% of known customers bring in 60% of known-customer revenue.
- The 865 customers with six or more orders are worth about £6,500 each, against about £360 for one-time buyers.
- Sales climb from September and peak in November at £1.43 million.
- The Netherlands is the largest market outside the UK, with about £3,000 of revenue per order.

## Database

| Table | Rows | Key |
|---|---|---|
| customers | 4,362 | `customer_id` |
| products | 3,805 | `product_id` |
| orders | 23,195 | `order_id`, links to customers |
| order_items | 531,172 | `item_id`, links to orders and products |

[schema.sql](schema.sql) enforces primary keys, foreign keys and checks on quantity and price.

## Queries

| Query | Question | SQL used |
|---|---|---|
| [01](queries/01_monthly_revenue.sql) | How does revenue change each month? | CTE, `LAG` |
| [02](queries/02_top_products.sql) | Which products earn the most? | `JOIN`, `RANK` |
| [03](queries/03_category_sales.sql) | What does each category bring in? | Window total over groups |
| [04](queries/04_top_countries.sql) | Which markets outside the UK are largest? | Conditional counts |
| [05](queries/05_customer_concentration.sql) | How much comes from the best customers? | `NTILE` |
| [06](queries/06_repeat_customers.sql) | What are repeat customers worth? | CTE, `CASE` |
| [07](queries/07_customers_to_win_back.sql) | Which valuable customers have gone quiet? | Subqueries |
| [08](queries/08_cancellations.sql) | How much is lost to cancellations? | Conditional sums |

## Run it

```bash
pip install -r requirements.txt
python load_data.py      # downloads the data and builds shop.db
python run_queries.py    # prints all eight results
pytest
```

## Decisions and limits

- Exact duplicate rows, postage, fees and zero-price stock corrections are removed.
- Guest orders are kept in sales totals but left out of customer queries, because they have no customer ID.
- The data has no categories. `load_data.py` assigns them from words in the product name, and 31% of revenue stays in "Other".
- December 2011 stops on the 9th, so its drop in revenue is not a real fall.

## Data

Chen, D. (2015). *Online Retail*. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33. Licensed CC BY 4.0. It is downloaded by the script and not stored here.
