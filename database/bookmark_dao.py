# database/bookmark_dao.py
from database.db_core import get_connection

def add_bookmark(url: str, title: str):
    """Thêm một URL vào dấu trang (Bỏ qua nếu đã tồn tại)."""
    if not url or url.strip() == "about:blank":
        return
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT OR IGNORE INTO bookmarks (url, title) VALUES (?, ?)", (url, title))
        conn.commit()

def remove_bookmark(url: str):
    """Xóa URL khỏi dấu trang."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM bookmarks WHERE url = ?", (url,))
        conn.commit()

def is_bookmarked(url: str) -> bool:
    """Kiểm tra xem URL hiện tại có đang được bookmark không (phục vụ nút Ngôi sao)."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM bookmarks WHERE url = ?", (url,))
        return cursor.fetchone() is not None

def get_all_bookmarks() -> list[dict]:
    """Lấy toàn bộ danh sách dấu trang."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT url, title, created_at FROM bookmarks ORDER BY created_at DESC")
        return [dict(row) for row in cursor.fetchall()]