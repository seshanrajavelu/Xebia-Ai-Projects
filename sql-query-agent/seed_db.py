"""
Creates and seeds sample_store.db with customers, products, and orders tables.
Run once: python seed_db.py
"""
import sqlite3

conn = sqlite3.connect("sample_store.db")
cur = conn.cursor()

cur.executescript("""
CREATE TABLE IF NOT EXISTS customers (
    customer_id   INTEGER PRIMARY KEY,
    first_name    TEXT NOT NULL,
    last_name     TEXT NOT NULL,
    email         TEXT,
    country       TEXT
);

CREATE TABLE IF NOT EXISTS products (
    product_id    INTEGER PRIMARY KEY,
    name          TEXT NOT NULL,
    category      TEXT,
    price         REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
    order_id      INTEGER PRIMARY KEY,
    customer_id   INTEGER REFERENCES customers(customer_id),
    product_id    INTEGER REFERENCES products(product_id),
    quantity      INTEGER NOT NULL,
    order_date    TEXT NOT NULL
);
""")

customers = [
    (1,  "Luís",     "Gonçalves", "luis@email.com",    "Brazil"),
    (2,  "Leonie",   "Köhler",    "leonie@email.com",  "Germany"),
    (3,  "François", "Tremblay",  "franc@email.com",   "Canada"),
    (4,  "Bjørn",    "Hansen",    "bjorn@email.com",   "Norway"),
    (5,  "František","Wichterlová","fran@email.com",   "Czech Republic"),
    (6,  "Helena",   "Holý",      "helena@email.com",  "Czech Republic"),
    (7,  "Astrid",   "Gruber",    "astrid@email.com",  "Austria"),
    (8,  "Daan",     "Peeters",   "daan@email.com",    "Belgium"),
    (9,  "Kara",     "Nielsen",   "kara@email.com",    "Denmark"),
    (10, "Eduardo",  "Martins",   "edu@email.com",     "Brazil"),
    (11, "Alexandre","Rocha",     "alex@email.com",    "Brazil"),
    (12, "Roberto",  "Almeida",   "rob@email.com",     "Brazil"),
    (13, "Fernanda", "Ramos",     "fer@email.com",     "Brazil"),
    (14, "Mark",     "Philips",   "mark@email.com",    "Canada"),
    (15, "Jennifer", "Peterson",  "jen@email.com",     "USA"),
    (16, "Frank",    "Harris",    "frank@email.com",   "USA"),
    (17, "Jack",     "Smith",     "jack@email.com",    "USA"),
    (18, "Michelle", "Brooks",    "mich@email.com",    "USA"),
    (19, "Tim",      "Goyer",     "tim@email.com",     "USA"),
    (20, "Dan",      "Miller",    "dan@email.com",     "USA"),
]

products = [
    (1, "Rock Album",       "Music",       9.99),
    (2, "Jazz Collection",  "Music",      14.99),
    (3, "Classical Box",    "Music",      19.99),
    (4, "Pop Singles",      "Music",       7.99),
    (5, "Blues Anthology",  "Music",      12.99),
    (6, "Headphones",       "Electronics",49.99),
    (7, "USB Cable",        "Electronics", 4.99),
    (8, "Vinyl Cleaner",    "Accessories", 8.99),
    (9, "Gift Card $20",    "Gift",       20.00),
   (10, "Gift Card $50",    "Gift",       50.00),
]

orders = [
    (1,  1,  1, 2, "2023-01-05"), (2,  1,  6, 1, "2023-01-05"),
    (3,  2,  2, 1, "2023-01-10"), (4,  3,  3, 1, "2023-01-15"),
    (5,  4,  4, 3, "2023-02-01"), (6,  5,  5, 1, "2023-02-10"),
    (7,  6,  1, 1, "2023-02-14"), (8,  7,  2, 2, "2023-02-20"),
    (9,  8,  6, 1, "2023-03-01"), (10, 9,  7, 4, "2023-03-05"),
    (11,10,  3, 2, "2023-03-10"), (12,10,  9, 1, "2023-03-10"),
    (13,11,  4, 1, "2023-03-15"), (14,11, 10, 1, "2023-03-15"),
    (15,12,  1, 3, "2023-04-01"), (16,12,  6, 2, "2023-04-01"),
    (17,13,  2, 1, "2023-04-10"), (18,14,  5, 2, "2023-04-15"),
    (19,15,  3, 1, "2023-05-01"), (20,15,  8, 2, "2023-05-01"),
    (21,16,  6, 1, "2023-05-10"), (22,17,  1, 4, "2023-05-15"),
    (23,18,  2, 1, "2023-06-01"), (24,19,  9, 3, "2023-06-10"),
    (25,20, 10, 2, "2023-06-15"), (26, 1,  4, 1, "2023-07-01"),
    (27, 2,  7, 2, "2023-07-05"), (28, 3,  6, 1, "2023-07-10"),
    (29, 4,  5, 1, "2023-07-15"), (30, 5,  3, 2, "2023-08-01"),
]

cur.executemany("INSERT OR IGNORE INTO customers VALUES (?,?,?,?,?)", customers)
cur.executemany("INSERT OR IGNORE INTO products VALUES (?,?,?,?)", products)
cur.executemany("INSERT OR IGNORE INTO orders VALUES (?,?,?,?,?)", orders)

conn.commit()
conn.close()
print("sample_store.db created and seeded successfully.")
