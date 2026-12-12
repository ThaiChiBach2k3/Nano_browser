# ui/bookmark_dialog.py
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout,
                             QPushButton, QListWidget, QListWidgetItem, QMessageBox)
from database import bookmark_dao
from PyQt6.QtCore import Qt

class BookmarkDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Quản lý Bookmark")
        self.resize(600, 400)
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        self.list_widget = QListWidget()
        self.list_widget.itemDoubleClicked.connect(self.on_item_double_clicked)
        layout.addWidget(self.list_widget)

        # Nút công cụ
        btn_layout = QHBoxLayout()
        btn_delete = QPushButton("Xóa Bookmark đã chọn")
        btn_delete.clicked.connect(self.delete_selected)
        btn_layout.addWidget(btn_delete)
        layout.addLayout(btn_layout)

    def load_data(self):
        self.list_widget.clear()
        bookmarks = bookmark_dao.get_all_bookmarks()
        for bm in bookmarks:
            # Hiển thị Tiêu đề, gắn URL vào data ẩn của item
            item = QListWidgetItem(f"⭐ {bm['title']} ({bm['url']})")
            item.setData(Qt.ItemDataRole.UserRole, bm['url']) # 256 là Qt.ItemDataRole.UserRole
            self.list_widget.addItem(item)

    def delete_selected(self):
        selected_items = self.list_widget.selectedItems()
        if not selected_items:
            return
        url = selected_items[0].data(Qt.ItemDataRole.UserRole)
        bookmark_dao.remove_bookmark(url)
        self.load_data() # Cập nhật lại danh sách

    def on_item_double_clicked(self, item):
        self.selected_url = item.data(Qt.ItemDataRole.UserRole)
        self.accept() # Đóng cửa sổ và trả về mã Thành công