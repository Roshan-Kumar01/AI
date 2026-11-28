"""Create and seed the local SQLite product catalog and orders table."""

import os
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = Path(os.getenv("DB_PATH", ROOT / "resources" / "store.db"))
if not DB_PATH.is_absolute():
    DB_PATH = ROOT / DB_PATH


def create_database() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY, name TEXT NOT NULL, category TEXT,
                price REAL, description TEXT, is_organic INTEGER DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT, product_id INTEGER,
                rating REAL, reviewer_name TEXT, review_text TEXT,
                FOREIGN KEY (product_id) REFERENCES products(id)
            );
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT, product_id INTEGER NOT NULL,
                product_name TEXT NOT NULL, price REAL NOT NULL,
                ordered_at TEXT NOT NULL DEFAULT (datetime('now')),
                FOREIGN KEY (product_id) REFERENCES products(id)
            );
        """)
        count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if count == 0:
            products = [
                (1,"Organic Raw Honey","honey",14.99,"Pure organic raw honey, unfiltered and cold-pressed",1),
                (2,"Wildflower Honey","honey",12.99,"Natural wildflower honey from local beekeepers",0),
                (3,"Organic Manuka Honey","honey",29.99,"Premium organic Manuka honey from New Zealand",1),
                (4,"Clover Honey","honey",8.99,"Classic clover honey, smooth and sweet",0),
                (5,"Organic Buckwheat Honey","honey",18.99,"Dark, robust organic buckwheat honey",1),
                (6,"Orange Blossom Honey","honey",15.99,"Light and floral orange blossom honey",0),
                (7,"Organic Acacia Honey","honey",17.99,"Light and mild organic acacia honey",1),
                (8,"Creamed Honey","honey",11.99,"Smooth creamed honey with spreadable texture",0),
                (9,"Organic Extra Virgin Olive Oil","oil",16.99,"Cold-pressed organic EVOO",1),
                (10,"Coconut Oil","oil",12.49,"Refined coconut oil for high-heat cooking",0),
                (11,"Organic Flaxseed Oil","oil",14.99,"Cold-pressed organic flaxseed oil",1),
                (12,"Avocado Oil","oil",18.99,"Cold-pressed avocado oil",0),
                (13,"Organic Almonds","nuts",11.99,"Raw organic almonds, unsalted",1),
                (14,"Roasted Cashews","nuts",9.99,"Lightly salted dry-roasted cashews",0),
                (15,"Organic Chia Seeds","seeds",8.49,"Organic black chia seeds",1),
                (16,"Mixed Nuts","nuts",13.99,"Walnuts, pecans, almonds and Brazil nuts",0),
                (17,"Organic Quinoa","grains",10.99,"Organic white quinoa, gluten-free",1),
                (18,"Rolled Oats","grains",5.49,"Whole grain rolled oats",0),
                (19,"Organic Brown Rice","grains",7.99,"Long-grain organic brown rice",1),
                (20,"Steel-Cut Oats","grains",6.99,"Traditional steel-cut oats",0),
                (21,"Organic Green Tea","tea",12.99,"Japanese organic sencha green tea",1),
                (22,"Chamomile Tea","tea",8.99,"Dried chamomile flowers, caffeine-free",0),
                (23,"Organic Ethiopian Coffee","coffee",16.99,"Single-origin organic Arabica",1),
                (24,"Dark Roast Espresso Blend","coffee",14.49,"Bold dark roast espresso blend",0),
                (25,"Organic Granola","snacks",9.99,"Organic oat granola with honey and almonds",1),
                (26,"Rice Cakes","snacks",4.49,"Lightly salted brown rice cakes",0),
                (27,"Organic Dried Mango","snacks",7.99,"Unsweetened organic dried mango",1),
                (28,"Trail Mix","snacks",8.49,"Trail mix with raisins, candy and nuts",0),
                (29,"Organic Almond Milk","dairy-alt",4.99,"Unsweetened organic almond milk",1),
                (30,"Oat Milk","dairy-alt",4.49,"Barista-style oat milk",0),
                (31,"Organic Coconut Milk","dairy-alt",3.99,"Full-fat organic coconut milk",1),
                (32,"Soy Milk","dairy-alt",3.49,"Unsweetened soy milk",0),
            ]
            conn.executemany("INSERT INTO products VALUES (?, ?, ?, ?, ?, ?)", products)
        if conn.execute("SELECT COUNT(*) FROM reviews").fetchone()[0] == 0:
            review_rows = {
                1:[5,4,5,4.5],2:[4,3.5,4],3:[5,4.5,5],4:[3.5,3.5,3.5],
                5:[5,4,5,4.5],6:[4,4.5,4],7:[5,4.5,4.5,5],8:[4,4,4],
                9:[5,4.5,4.5],10:[4,3.5,3.5],11:[5,4,4.5],12:[4.5,4,4.5],
                13:[5,4.5,4.5,5],14:[4,4,4],15:[4.5,4.5,4.5],16:[4,3.5,4,3.5],
                17:[5,4.5,4.5],18:[4.5,4,4.5],19:[4.5,4.5,4.5],20:[4,3.5,4],
                21:[5,4.5,4.5],22:[4,4.5,4],23:[5,4.5,4.5,5],24:[4,4,4],
                25:[4.5,4.5,4.5],26:[4,3.5,4],27:[5,4.5,4.5],28:[4,3.5,3.5],
                29:[4.5,4.5,4.5],30:[4.5,4,4.5],31:[4.5,4.5,4.5],32:[4,3.5,3.5],
            }
            conn.executemany(
                "INSERT INTO reviews (product_id, rating) VALUES (?, ?)",
                [(pid, rating) for pid, ratings in review_rows.items() for rating in ratings],
            )


if __name__ == "__main__":
    create_database()
    print(f"Database ready at {DB_PATH}")
