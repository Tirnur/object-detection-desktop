import sqlite3
import json
from datetime import datetime

DB_PATH = "detected_images.db"

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS images (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                path TEXT UNIQUE,
                objects TEXT,
                bounding_boxes TEXT,
                detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_image(path: str, objects: list, bounding_boxes: list):
    current_date = datetime.now().strftime("%Y-%m-%d")
    
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT OR REPLACE INTO images (id, path, objects, bounding_boxes, detected_at)
            VALUES (
                COALESCE((SELECT id FROM images WHERE path = ?), NULL),
                ?,
                ?,
                ?,
                ?
            )
        """, (path, path, ",".join(objects), json.dumps(bounding_boxes), current_date))

def get_all_images():
    with sqlite3.connect(DB_PATH) as conn:
        return conn.execute("""
            SELECT id, path, objects, detected_at
            FROM images 
            ORDER BY detected_at DESC
        """).fetchall()

def get_image_data(img_id):
    with sqlite3.connect(DB_PATH) as conn:
        return conn.execute("""
            SELECT path, bounding_boxes FROM images WHERE id = ?
        """, (img_id,)).fetchone()

def get_unique_classes():
    with sqlite3.connect(DB_PATH) as conn:
        results = conn.execute("SELECT objects FROM images").fetchall()
        classes = set()
        for row in results:
            classes.update(cls.strip() for cls in row[0].split(",") if cls.strip())
        return sorted(classes)

def search_images(classes=None, date_from=None, date_to=None):
    query = "SELECT id, path, objects, datetime(detected_at) FROM images WHERE 1=1"
    params = []
    
    if classes:
        for cls in classes:
            query += " AND objects LIKE ?"
            params.append(f"%{cls}%")
    
    if date_from:
        query += " AND detected_at >= ?"
        params.append(date_from)
    
    if date_to:
        query += " AND detected_at <= ?"
        params.append(date_to)
    
    with sqlite3.connect(DB_PATH) as conn:
        return conn.execute(query, params).fetchall()

def delete_record(image_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM images WHERE id=?", (image_id,))