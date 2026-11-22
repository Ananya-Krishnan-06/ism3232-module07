-- schema.sql
-- The Hair Fairy: orders, products, and changes waiting for staff.

CREATE TABLE IF NOT EXISTS customers (
    customer_id         TEXT PRIMARY KEY,
    customer_name       TEXT NOT NULL,
    hair_type           TEXT NOT NULL,
    product_type_wanted TEXT NOT NULL,
    address             TEXT NOT NULL,
    order_status        TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    product_id       TEXT PRIMARY KEY,
    brand            TEXT NOT NULL,
    product_type     TEXT NOT NULL,
    suited_hair_type TEXT NOT NULL,
    price            REAL NOT NULL,
    stock            INTEGER NOT NULL
);

-- Starts empty: requests appear when the agent files them.
-- customer_id is the record's ID column, as on the starters page.
CREATE TABLE IF NOT EXISTS change_requests (
    number      INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id TEXT NOT NULL,
    new_value   TEXT NOT NULL,
    status      TEXT NOT NULL DEFAULT 'waiting'
);

INSERT OR IGNORE INTO customers VALUES
    ('C100', 'Eliza Perez',   '3B curly', 'curl cream',  '12 Circe Road',    'processing'),
    ('C101', 'Marcus Bell',   '4C coily', 'conditioner', '48 Harbor Lane',   'shipped'),
    ('C102', 'Priya Nair',    '2A wavy',  'shampoo',     '7 Orchid Court',   'delivered'),
    ('C103', 'Tom Reyes',     '1A straight', 'shampoo',  '231 Palm Avenue',  'processing'),
    ('C104', 'Ana Lopez',     '3A curly', 'curl cream',  '90 Bayshore Drive','shipped'),
    ('C105', 'Jordan Lee',    '4A coily', 'conditioner', '15 Magnolia Street','delivered');

INSERT OR IGNORE INTO products VALUES
    ('P200', 'Curlish',      'curl cream',  '3B curly',    24.00, 15),
    ('P201', 'CoilCare',     'conditioner', '4C coily',    19.50, 8),
    ('P202', 'Wave & Co.',   'shampoo',     '2A wavy',     16.00, 22),
    ('P203', 'SilkStraight', 'shampoo',     '1A straight', 14.00, 0),
    ('P204', 'Curlish',      'conditioner', '3A curly',    21.00, 11),
    ('P205', 'CoilCare',     'curl cream',  '4A coily',    26.00, 6);