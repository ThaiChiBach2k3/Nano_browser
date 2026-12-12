# ui/history_dialog.py
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLineEdit,
                             QPushButton, QTableWidget, QTableWidgetItem,
                             QHeaderView, QMessageBox)
from PyQt6.QtCore import Qt
from database import history_dao


class HistoryDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Lịch sử duyệt web")
        self.resize(800, 600)
        self.setup_ui()
        self.load_data()  # Tự động nạp dữ liệu khi mở

    def setup_ui(self):
        layout = QVBoxLayout(self)

        # 1. Khu vực tìm kiếm và công cụ
        toolbar_layout = QHBoxLayout()

        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Tìm kiếm trong lịch sử (Enter)...")
        self.search_bar.returnPressed.connect(self.search_history)
        toolbar_layout.addWidget(self.search_bar)

        btn_delete_selected = QPushButton("Xóa mục đã chọn")
        btn_delete_selected.setAutoDefault(False)
        btn_delete_selected.setDefault(False)
        btn_delete_selected.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        btn_delete_selected.clicked.connect(self.delete_selected_items)
        toolbar_layout.addWidget(btn_delete_selected)

        btn_clear = QPushButton("Xóa toàn bộ lịch sử")
        btn_clear.setAutoDefault(False)
        btn_clear.setDefault(False)
        btn_clear.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        btn_clear.clicked.connect(self.clear_history)
        toolbar_layout.addWidget(btn_clear)

        layout.addLayout(toolbar_layout)

        # 2. Bảng hiển thị dữ liệu (Table)
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Tiêu đề", "URL", "Thời gian", "Lượt truy cập"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)  # Chọn cả dòng
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)  # Không cho sửa trực tiếp

        # Bắt sự kiện nháy đúp chuột để mở lại trang
        self.table.itemDoubleClicked.connect(self.on_item_double_clicked)

        layout.addWidget(self.table)

    def delete_selected_items(self):
        """Xóa một hoặc nhiều dòng đang được bôi đen"""
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.information(self, "Thông báo", "Vui lòng chọn ít nhất một mục để xóa.")
            return

        reply = QMessageBox.question(
            self,
            "Xóa lịch sử",
            f"Bạn có chắc muốn xóa {len(selected_rows)} mục đã chọn?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            for index in selected_rows:
                url_item = self.table.item(index.row(), 1)
                if url_item:
                    history_dao.delete_history_by_url(url_item.text())
            self.search_history()

    def load_data(self, keyword=""):
        """Nạp dữ liệu từ SQLite vào bảng, hỗ trợ tìm kiếm"""
        self.table.setRowCount(0)  # Xóa sạch bảng cũ

        if keyword:
            records = history_dao.search_history(keyword)
        else:
            records = history_dao.get_recent_history(100)  # Lấy 100 trang gần nhất

        for row_idx, row_data in enumerate(records):
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(row_data["title"]))
            self.table.setItem(row_idx, 1, QTableWidgetItem(row_data["url"]))
            self.table.setItem(row_idx, 2, QTableWidgetItem(str(row_data.get("visit_time", ""))))
            self.table.setItem(row_idx, 3, QTableWidgetItem(str(row_data.get("visit_count", ""))))

    def search_history(self):
        keyword = self.search_bar.text().strip()
        self.load_data(keyword)

    def clear_history(self):
        reply = QMessageBox.question(self, "Xóa lịch sử",
                                     "Bạn có chắc chắn muốn xóa toàn bộ lịch sử duyệt web?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        if reply == QMessageBox.StandardButton.Yes:
            history_dao.clear_all_history()
            self.load_data()  # Tải lại bảng (bảng sẽ trống)

    def on_item_double_clicked(self, item):
        """Khi nháy đúp vào một dòng, lấy URL và phát tín hiệu/gọi hàm để trình duyệt mở"""
        row = item.row()
        url_item = self.table.item(row, 1)
        if url_item:
            self.selected_url = url_item.text()
            self.accept()  # Đóng dialog với mã thành công

