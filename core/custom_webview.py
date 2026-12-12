from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEnginePage
from database.history_dao import add_history

class CustomWebEngineView(QWebEngineView):
    def __init__(self, tab_manager, parent=None):
        super().__init__(parent)
        self.tab_manager = tab_manager

        # Bắt sự kiện tải xong trang web
        self.loadFinished.connect(self.on_load_finished)

    def on_load_finished(self, success: bool):
        if success:
            url_str = self.url().toString()
            page_title = self.title()

            # Ghi vào SQLite
            add_history(url=url_str, title=page_title)

    def createWindow(self, window_type: QWebEnginePage.WebWindowType) -> QWebEngineView:
        # Bắt sự kiện mở trang mới (target="_blank", window.open)
        # Tạo và trả về view của tab mới để Qt WebEngine tự load URL vào đó
        new_view = self.tab_manager.add_new_tab()
        return new_view