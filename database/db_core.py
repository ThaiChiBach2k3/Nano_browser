import sqlite3
import os

DB_PATH = "browser_data.db"


def get_connection():
    """Tạo kết nối tới SQLite và trả về kết quả dạng Dictionary-like (Row)."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Cho phép truy cập cột theo tên (ví dụ: row['url'])
    return conn


def init_db():
    """Tạo các bảng cần thiết nếu chưa tồn tại."""
    with get_connection() as conn:
        cursor = conn.cursor()

        # Bảng lưu lịch sử duyệt web
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                title TEXT,
                visit_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                visit_count INTEGER DEFAULT 1
            )
        """)

        # Thêm Bảng lưu Dấu trang (Bookmark)
        cursor.execute("""
             CREATE TABLE IF NOT EXISTS bookmarks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                title TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
             )
        """)

        # Tạo index cho URL để tăng tốc độ truy vấn khi tìm kiếm trùng lặp
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_history_url ON history(url)")
        conn.commit()