import sqlite3
import os

def get_connection():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_dir, 'database.db')
    conn = sqlite3.connect(db_path)
    return conn

def get_all_cities():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM cities")
    cities = cursor.fetchall()
    conn.close()
    return cities

def get_city_by_id(city_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM cities WHERE id = ?", (city_id,))
    city = cursor.fetchone()
    conn.close()
    return city

def get_places_by_city(city_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM places WHERE city_id = ?", (city_id,))
    places = cursor.fetchall()
    conn.close()
    return places

def get_foods_by_city(city_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM foods WHERE city_id = ?", (city_id,))
    foods = cursor.fetchall()
    conn.close()
    return foods

# Kullanıcı işlemleri
def check_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
    user = cursor.fetchone()
    conn.close()
    return user

def register_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
    conn.commit()
    conn.close()

# Favori işlemleri
def add_favorite(city_id, city_name):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO favorites (city_id, city_name, date_added) VALUES (?, ?, datetime('now'))", (city_id, city_name))
    conn.commit()
    conn.close()

def get_favorites():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM favorites")
    favs = cursor.fetchall()
    conn.close()
    return favs

def remove_favorite(city_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM favorites WHERE city_id = ?", (city_id,))
    conn.commit()
    conn.close()

def is_favorite(city_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM favorites WHERE city_id = ?", (city_id,))
    result = cursor.fetchone()
    conn.close()
    return result is not None

# Gezi işlemleri
def add_trip(city_id, city_name, visit_date, notes):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO trips (city_id, city_name, visit_date, notes) VALUES (?, ?, ?, ?)", (city_id, city_name, visit_date, notes))
    conn.commit()
    conn.close()

def get_trips():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM trips")
    trips = cursor.fetchall()
    conn.close()
    return trips

# Anı işlemleri
def add_memory(city_id, city_name, memory_text):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO memories (city_id, city_name, memory_text, date_added) VALUES (?, ?, ?, datetime('now'))", (city_id, city_name, memory_text))
    conn.commit()
    conn.close()

def get_memories():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM memories")
    memories = cursor.fetchall()
    conn.close()
    return memories

# Puanlama işlemleri
def save_rating(item_id, item_type, item_name, city_id, rating):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM ratings WHERE item_id = ? AND item_type = ?", (item_id, item_type))
    existing = cursor.fetchone()
    if existing:
        cursor.execute("UPDATE ratings SET rating = ? WHERE item_id = ? AND item_type = ?", (rating, item_id, item_type))
    else:
        cursor.execute("INSERT INTO ratings (item_id, item_type, item_name, city_id, rating) VALUES (?, ?, ?, ?, ?)", (item_id, item_type, item_name, city_id, rating))
    conn.commit()
    conn.close()

def get_rating(item_id, item_type):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT rating FROM ratings WHERE item_id = ? AND item_type = ?", (item_id, item_type))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else 0

# ── Yorum işlemleri ─────────────────────────────────────────────────────────

def ensure_comments_table():
    """Yorumlar tablosunu oluşturur (yoksa)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city_id INTEGER NOT NULL,
            page_type TEXT NOT NULL,
            author TEXT NOT NULL DEFAULT 'Ben',
            text TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def add_comment(city_id, page_type, author, text):
    """
    Yeni yorum ekler.
    page_type: 'place' veya 'food'
    """
    ensure_comments_table()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO comments (city_id, page_type, author, text) VALUES (?, ?, ?, ?)",
        (city_id, page_type, author, text)
    )
    conn.commit()
    conn.close()

def get_comments(city_id, page_type):
    """
    Belirli bir şehir ve sayfa türüne ait yorumları döndürür.
    Yeni → eski sıralamayla.
    """
    ensure_comments_table()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, author, text, created_at FROM comments WHERE city_id=? AND page_type=? ORDER BY created_at DESC",
        (city_id, page_type)
    )
    rows = cursor.fetchall()
    conn.close()
    return rows

def delete_comment(comment_id):
    """Yorumu siler."""
    ensure_comments_table()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM comments WHERE id=?", (comment_id,))
    conn.commit()
    conn.close()