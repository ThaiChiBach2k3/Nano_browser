import sqlite3
from database.db_core import get_connection


def add_history(url: str, title: str):
    """
    Lưu hoặc cập nhật lượt truy cập vào lịch sử.
    Nếu URL đã tồn tại, tăng visit_count và cập nhật thời gian mới nhất.
    """
    # Không lưu trang trắng hoặc URL rác
    if not url or url.strip() in ("about:blank", "chrome://qtwebengine/"):
        return

    # Chuẩn hóa tiêu đề nếu trang web chưa kịp có title
    clean_title = title.strip() if title else url

    with get_connection() as conn:
        cursor = conn.cursor()

        # Kiểm tra xem URL này đã từng truy cập chưa
        cursor.execute("SELECT id FROM history WHERE url = ?", (url,))
        row = cursor.fetchone()

        if row:
            # Nếu đã có, cập nhật thời gian và tăng số lần truy cập
            cursor.execute("""
                UPDATE history
                SET title = ?, visit_time = CURRENT_TIMESTAMP, visit_count = visit_count + 1
                WHERE id = ?
            """, (clean_title, row["id"]))
        else:
            # Nếu là URL mới, thêm bản ghi mới
            cursor.execute("""
                INSERT INTO history (url, title)
                VALUES (?, ?)
            """, (url, clean_title))

        conn.commit()


def get_recent_history(limit: int = 50) -> list[dict]:
    """Lấy danh sách các trang vừa truy cập mới nhất."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, url, title, visit_time, visit_count
            FROM history
            ORDER BY visit_time DESC
            LIMIT ?
        """, (limit,))
        return [dict(row) for row in cursor.fetchall()]


def search_history(keyword: str, limit: int = 20) -> list[dict]:
    """Tìm kiếm lịch sử theo URL hoặc Title (phục vụ gợi ý thanh URL)."""
    with get_connection() as conn:
        cursor = conn.cursor()
        query = "%" + keyword + "%"
        cursor.execute("""
            SELECT url, title , visit_time, visit_count FROM history
            WHERE url LIKE ? OR title LIKE ?
            ORDER BY visit_count DESC, visit_time DESC
            LIMIT ?
        """, (query, query, limit))
        return [dict(row) for row in cursor.fetchall()]

def delete_history_by_url(url: str):
    """Xóa một mục lịch sử theo URL"""
    # Thay bằng hàm kết nối DB hiện tại trong history_dao.py của bạn
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM history WHERE url = ?", (url,))
        conn.commit()

def clear_all_history():
    """Xóa toàn bộ lịch sử."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM history")
        conn.commit()