from PyQt6.QtWidgets import QTabWidget, QWidget, QVBoxLayout, QPushButton
from PyQt6.QtCore import QUrl
from core.custom_webview import CustomWebEngineView

class TabManager(QTabWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setTabsClosable(True)
        self.setMovable(True)
        self.name= "bach"
        # Kết nối sự kiện đóng tab khi bấm nút 'X'
        self.tabCloseRequested.connect(self.close_tab)

        # Tạo nút '+' ở góc thanh Tab để mở tab mới nhanh
        add_tab_btn = QPushButton("+")
        add_tab_btn.setFixedWidth(30)
        add_tab_btn.clicked.connect(lambda: self.add_new_tab())
        self.setCornerWidget(add_tab_btn)

    def add_new_tab(self, url_str: str = "https://www.google.com") -> CustomWebEngineView:
        view = CustomWebEngineView(tab_manager=self)

        # Tạo widget chứa view
        index = self.addTab(view, "New Tab")
        self.setCurrentIndex(index)

        # Lắng nghe sự kiện để cập nhật tiêu đề và icon của tab
        view.titleChanged.connect(lambda title, v=view: self.update_tab_title(v, title))
        view.iconChanged.connect(lambda icon, v=view: self.setTabIcon(self.indexOf(v), icon))

        if url_str:
            view.setUrl(QUrl(url_str))

        return view

    def update_tab_title(self, view: CustomWebEngineView, title: str):
        idx = self.indexOf(view)
        if idx != -1:
            # Cắt ngắn tiêu đề nếu quá dài
            display_title = title[:15] + "..." if len(title) > 15 else title
            self.setTabText(idx, display_title or "New Tab")

    def close_tab(self, index: int):
        if self.count() > 1:
            widget = self.widget(index)
            self.removeTab(index)
            widget.deleteLater()  # Giải phóng bộ nhớ RAM
        else:
            # Nếu chỉ còn 1 tab duy nhất, đóng tab cũ và mở 1 tab mới trang chủ
            self.widget(index).deleteLater()
            self.removeTab(index)
            self.add_new_tab()