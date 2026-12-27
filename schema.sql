PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    country     TEXT NOT NULL
);

CREATE TABLE products (
    product_id TEXT PRIMARY KEY,
    name       TEXT NOT NULL,
    category   TEXT NOT NULL
);

-- customer_id is empty for guest checkouts, which are about a quarter of the rows.
CREATE TABLE orders (
    order_id     TEXT PRIMARY KEY,
    customer_id  INTEGER REFERENCES customers (customer_id),
    order_date   TEXT NOT NULL,
    country      TEXT NOT NULL,
    is_cancelled INTEGER NOT NULL CHECK (is_cancelled IN (0, 1))
);

-- Cancelled orders have negative quantities, so SUM(quantity * unit_price) is net revenue.
CREATE TABLE order_items (
    item_id    INTEGER PRIMARY KEY,
    order_id   TEXT NOT NULL REFERENCES orders (order_id),
    product_id TEXT NOT NULL REFERENCES products (product_id),
    quantity   INTEGER NOT NULL CHECK (quantity <> 0),
    unit_price REAL NOT NULL CHECK (unit_price > 0)
);

CREATE INDEX idx_orders_customer ON orders (customer_id);
CREATE INDEX idx_items_order ON order_items (order_id);
CREATE INDEX idx_items_product ON order_items (product_id);
