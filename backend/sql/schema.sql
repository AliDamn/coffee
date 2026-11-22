-- DALA Coffee — database schema (SQLite 3.35+).
-- Run:  python scripts/init_db.py          (schema + seed)
--   or: sqlite3 dala.db < sql/schema.sql && sqlite3 dala.db < sql/seed.sql
-- Must stay in sync with app/db/models.py (checked by tests/test_schema.py).

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS notifications;
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS subscriptions;
DROP TABLE IF EXISTS stores;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id             INTEGER      PRIMARY KEY AUTOINCREMENT,
    email          VARCHAR(255) NOT NULL UNIQUE,
    password_hash  VARCHAR(255) NOT NULL,
    full_name      VARCHAR(100) NOT NULL,
    stars          INTEGER      NOT NULL DEFAULT 0,
    created_at     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT ck_users_stars CHECK (stars >= 0)
);

CREATE TABLE categories (
    id            INTEGER     PRIMARY KEY AUTOINCREMENT,
    slug          VARCHAR(40) NOT NULL UNIQUE,
    name          VARCHAR(60) NOT NULL,
    map_location  VARCHAR(60)
);

CREATE TABLE products (
    id            INTEGER      PRIMARY KEY AUTOINCREMENT,
    category_id   INTEGER      NOT NULL REFERENCES categories(id),
    slug          VARCHAR(60)  NOT NULL UNIQUE,
    name          VARCHAR(100) NOT NULL,
    name_kz       VARCHAR(100) NOT NULL,
    description   TEXT         NOT NULL DEFAULT '',
    kind          VARCHAR(10)  NOT NULL,
    price         INTEGER      NOT NULL,
    size_ml       INTEGER,
    weight_g      INTEGER,
    is_available  BOOLEAN      NOT NULL DEFAULT TRUE,
    CONSTRAINT ck_products_price CHECK (price > 0),
    CONSTRAINT ck_products_kind  CHECK (kind IN ('drink','food','beans','gift'))
);
CREATE INDEX ix_products_category ON products(category_id);

CREATE TABLE stores (
    id         INTEGER      PRIMARY KEY AUTOINCREMENT,
    city       VARCHAR(60)  NOT NULL,
    name       VARCHAR(100) NOT NULL,
    address    VARCHAR(200) NOT NULL,
    opens_at   VARCHAR(5)   NOT NULL,
    closes_at  VARCHAR(5)   NOT NULL,
    tags       VARCHAR(200) NOT NULL DEFAULT ''
);
CREATE INDEX ix_stores_city ON stores(city);

CREATE TABLE orders (
    id              INTEGER     PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER     REFERENCES users(id) ON DELETE SET NULL,
    status          VARCHAR(12) NOT NULL DEFAULT 'PENDING',
    subtotal        INTEGER     NOT NULL,
    discount        INTEGER     NOT NULL DEFAULT 0,
    total           INTEGER     NOT NULL,
    promo_code      VARCHAR(20),
    payment_method  VARCHAR(20) NOT NULL,
    stars_earned    INTEGER     NOT NULL DEFAULT 0,
    created_at      DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT ck_orders_status CHECK (status IN ('PENDING','PAID','FAILED','CANCELLED')),
    CONSTRAINT ck_orders_money  CHECK (total >= 0 AND discount >= 0 AND subtotal >= 0)
);
CREATE INDEX ix_orders_user ON orders(user_id);

CREATE TABLE order_items (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id    INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id  INTEGER NOT NULL REFERENCES products(id),
    quantity    INTEGER NOT NULL,
    unit_price  INTEGER NOT NULL,
    CONSTRAINT ck_order_items_quantity CHECK (quantity BETWEEN 1 AND 99),
    CONSTRAINT ck_order_items_price    CHECK (unit_price > 0)
);
CREATE INDEX ix_order_items_order ON order_items(order_id);

CREATE TABLE payments (
    id           INTEGER     PRIMARY KEY AUTOINCREMENT,
    order_id     INTEGER     NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    provider     VARCHAR(20) NOT NULL,
    external_id  VARCHAR(64),
    amount       INTEGER     NOT NULL,
    status       VARCHAR(12) NOT NULL,
    created_at   DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT ck_payments_status CHECK (status IN ('SUCCEEDED','FAILED','REFUNDED'))
);
CREATE INDEX ix_payments_order ON payments(order_id);

CREATE TABLE notifications (
    id          INTEGER      PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER      NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    order_id    INTEGER      REFERENCES orders(id) ON DELETE SET NULL,
    message     VARCHAR(500) NOT NULL,
    is_read     BOOLEAN      NOT NULL DEFAULT FALSE,
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX ix_notifications_user ON notifications(user_id);

CREATE TABLE subscriptions (
    id          INTEGER      PRIMARY KEY AUTOINCREMENT,
    email       VARCHAR(255) NOT NULL UNIQUE,
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);
