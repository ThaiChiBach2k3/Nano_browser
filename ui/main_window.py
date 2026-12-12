from PyQt6.QtWidgets import (QMainWindow, QToolBar, QLineEdit, QVBoxLayout,
                             QWidget, QMessageBox, QDialog, QCompleter, QTreeView,
                             QHeaderView)
from PyQt6.QtCore import QUrl, Qt, QTimer
from ui.tab_manager import TabManager
from PyQt6.QtGui import QAction, QIcon, QStandardItemModel, QStandardItem
from PyQt6.QtWidgets import QStyle, QLabel
from ai.dom_parser import extract_clean_text
from ai.AIworker import AIWorker
from ui.history_dialog import HistoryDialog
from database import bookmark_dao, history_dao
from ui.bookmark_dialog import BookmarkDialog
from PyQt6.QtWebEngineCore import QWebEngineProfile
from core.download_manager import DownloadManager
from ui.ai_sidebar import AISidebar

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Nano")
        self.resize(1200, 800)


        # 1. Khai báo TabManager làm khu vực hiển thị trung tâm
        self.tab_manager = TabManager(self)
        self.setCentralWidget(self.tab_manager)

        # 4. Khởi tạo Trình quản lý tải xuống
        self.download_manager = DownloadManager()

        # 2. Tạo thanh công cụ Navigation Bar
        self.setup_nav_bar()

        # 3. Kết nối sự kiện đồng bộ URL
        self.tab_manager.currentChanged.connect(self.on_tab_changed)

        # Mở tab mặc định đầu tiên
        self.tab_manager.add_new_tab("https://www.google.com")

        # 5. Bắt tín hiệu tải file từ Profile mặc định
        profile = QWebEngineProfile.defaultProfile()
        profile.downloadRequested.connect(self.download_manager.handle_download_request)

        # 6. Langchain AI agent
        self.ai_sidebar = AISidebar(self.tab_manager, self)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.ai_sidebar)
        self.ai_sidebar.hide()

    def setup_nav_bar(self):
        nav_toolbar = QToolBar("Navigation")
        self.addToolBar(nav_toolbar)

        # 1. Nút Back
        self.back_btn = QAction(self.style().standardIcon(QStyle.StandardPixmap.SP_ArrowBack), "Back", self)
        self.back_btn.triggered.connect(self.navigate_back)
        nav_toolbar.addAction(self.back_btn)

        # 2. Nút Forward
        self.forward_btn = QAction(self.style().standardIcon(QStyle.StandardPixmap.SP_ArrowForward), "Forward", self)
        self.forward_btn.triggered.connect(self.navigate_forward)
        nav_toolbar.addAction(self.forward_btn)

        # 3. Nút Reload
        self.reload_btn = QAction(self.style().standardIcon(QStyle.StandardPixmap.SP_BrowserReload), "Reload", self)
        self.reload_btn.triggered.connect(self.reload_page)
        nav_toolbar.addAction(self.reload_btn)

        nav_toolbar.addSeparator()  # Thêm vạch kẻ phân cách

        # 5. Thanh nhập URL
        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Nhập địa chỉ web hoặc tìm trong lịch sử...")
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        nav_toolbar.addWidget(self.url_bar)
        # Model 2 cột: Cột 0 là URL, Cột 1 là Title
        self.suggestion_model = QStandardItemModel(0, 2, self)
        # Thiết lập QCompleter
        self.url_completer = QCompleter(self.suggestion_model, self)
        self.url_completer.setCompletionMode(QCompleter.CompletionMode.UnfilteredPopupCompletion)
        self.url_completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.url_completer.setCompletionColumn(0)  # Khi chọn dòng, chỉ điền cột 0 (URL) vào url_bar
        self.url_completer.setMaxVisibleItems(8)  # Tối đa 8 gợi ý hiển thị cùng lúc
        # Tùy chỉnh dropdown hiển thị 2 cột gọn gàng
        popup = QTreeView()
        popup.setRootIsDecorated(False)
        popup.setHeaderHidden(True)
        popup.setUniformRowHeights(True)
        self.url_completer.setPopup(popup)
        popup.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        popup.header().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.url_bar.setCompleter(self.url_completer)
        # Timer debounce (trì hoãn 150ms sau khi ngừng gõ mới query DB)
        self.suggest_timer = QTimer(self)
        self.suggest_timer.setSingleShot(True)
        self.suggest_timer.setInterval(150)
        self.suggest_timer.timeout.connect(self.update_url_suggestions)
        # Kết nối sự kiện gõ phím và chọn gợi ý
        self.url_bar.textEdited.connect(self.on_url_text_edited)
        self.url_completer.activated.connect(self.on_suggestion_activated)

        # 6. Thêm nút gọi AI vào cuối thanh công cụ
        self.ai_summary_btn = QAction("✨ AI Summary", self)
        self.ai_summary_btn.triggered.connect(self.trigger_ai_extraction)
        nav_toolbar.addAction(self.ai_summary_btn)

        # Thêm nút Mở Lịch sử
        self.history_btn = QAction("🕒 History", self)
        self.history_btn.triggered.connect(self.show_history_dialog)
        nav_toolbar.addAction(self.history_btn)

        # Thêm nút Đánh dấu (Star) nằm ngay sau URL Bar
        self.star_btn = QAction("☆", self)  # Dùng text ký tự hoặc đổi thành QIcon sau
        self.star_btn.triggered.connect(self.toggle_bookmark)
        nav_toolbar.addAction(self.star_btn)

        nav_toolbar.addSeparator()

        # Nút Mở Dialog Bookmark (Nằm cạnh History)
        self.bookmark_btn = QAction("📑 Bookmarks", self)
        self.bookmark_btn.triggered.connect(self.show_bookmark_dialog)
        nav_toolbar.addAction(self.bookmark_btn)

        # Thêm nút Download (mở cửa sổ quản lý)
        self.download_btn = QAction("⬇️ Downloads", self)
        self.download_btn.triggered.connect(self.download_manager.show)
        nav_toolbar.addAction(self.download_btn)

        # hỏi đáp với AI
        self.ai_chat_btn = QAction("🤖 Hỏi AI", self)
        self.ai_chat_btn.triggered.connect(
            lambda: self.ai_sidebar.setVisible(not self.ai_sidebar.isVisible())
        )
        nav_toolbar.addAction(self.ai_chat_btn)

    def on_url_text_edited(self, text: str):
        """Chỉ chạy khi người dùng tự gõ phím (không bị kích hoạt khi trình duyệt tự đổi URL)."""
        if not text.strip():
            self.suggest_timer.stop()
            self.url_completer.popup().hide()
            return
        self.suggest_timer.start()

    def update_url_suggestions(self):
        """Truy vấn SQLite và đổ dữ liệu gợi ý vào dropdown."""
        keyword = self.url_bar.text().strip()
        if not keyword:
            return

        records = history_dao.search_history(keyword, limit=8)

        # Xóa các dòng cũ nhưng giữ nguyên cấu trúc 2 cột (không dùng .clear())
        self.suggestion_model.removeRows(0, self.suggestion_model.rowCount())

        if not records:
            self.url_completer.popup().hide()
            return

        for row in records:
            url_item = QStandardItem(row["url"])
            title_item = QStandardItem(row.get("title") or "")
            # Làm mờ nhẹ cột tiêu đề để dễ phân biệt với URL
            title_item.setForeground(Qt.GlobalColor.gray)
            self.suggestion_model.appendRow([url_item, title_item])

        # Mở dropdown hiển thị kết quả mới nạp
        self.url_completer.complete()

    def on_suggestion_activated(self, url: str):
        """Khi người dùng click chuột hoặc bấm Enter chọn 1 dòng trong dropdown."""
        self.suggest_timer.stop()
        self.url_bar.setText(url)
        self.navigate_to_url()

    def toggle_bookmark(self):
        current_view = self.tab_manager.currentWidget()
        if current_view:
            url = current_view.url().toString()
            title = current_view.title()

            if bookmark_dao.is_bookmarked(url):
                bookmark_dao.remove_bookmark(url)
            else:
                bookmark_dao.add_bookmark(url, title)

            # Cập nhật lại icon nút
            self.update_bookmark_icon(url)

    def update_bookmark_icon(self, url: str):
        # Đổi biểu tượng ngôi sao nếu trang đã được lưu
        if bookmark_dao.is_bookmarked(url):
            self.star_btn.setText("★")  # Sao đặc (Đã lưu)
        else:
            self.star_btn.setText("☆")  # Sao rỗng (Chưa lưu)

    # Viết thêm hàm xử lý mở Dialog
    def show_history_dialog(self):
        dialog = HistoryDialog(self)
        # Sử dụng exec() để mở dạng Modal (khóa cửa sổ chính cho đến khi đóng dialog)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            # Nếu dialog trả về Accepted (nghĩa là người dùng đã nháy đúp vào 1 URL)
            if hasattr(dialog, 'selected_url'):
                # Mở tab mới với URL đã chọn
                self.tab_manager.add_new_tab(dialog.selected_url)

    # Viết thêm hàm xử lý sự kiện click
    def trigger_ai_extraction(self):
        current_view = self.tab_manager.currentWidget()
        if current_view:
            # Gửi current_view và truyền hàm hứng kết quả (callback)
            print("Đang trích xuất văn bản...")
            extract_clean_text(current_view, self.on_text_extracted)

    def on_text_extracted(self, text):
        """Hàm callback nhận text từ JavaScript"""
        if not text or len(text) < 50:
            QMessageBox.warning(self, "Lỗi", "Trang web không có đủ nội dung văn bản để tóm tắt.")
            return

        # Đổi trạng thái hiển thị trên thanh tiêu đề hoặc status bar cho người dùng biết
        self.setWindowTitle("Đang nhờ AI tóm tắt... Vui lòng đợi!")

        # Khởi tạo và chạy luồng ngầm
        self.ai_worker = AIWorker(text)
        self.ai_worker.finished.connect(self.show_summary) # Khi xong thì gọi hàm show_summary
        self.ai_worker.start()

    def show_summary(self, summary_text):
        """Hiển thị kết quả tóm tắt lên UI"""
        # Trả lại tiêu đề cũ
        self.setWindowTitle("Nano")

        # Hiển thị popup chứa nội dung tóm tắt
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("✨ AI Summary")
        msg_box.setTextFormat(Qt.TextFormat.RichText)
        msg_box.setText("Tóm tắt nội dung trang:")
        msg_box.setInformativeText(summary_text)
        msg_box.exec()

    def navigate_back(self):
        print("back")
        current_view = self.tab_manager.currentWidget()
        if current_view :
            current_view.back()

    def navigate_forward(self):
        print("forward")
        current_view = self.tab_manager.currentWidget()
        if current_view:
            current_view.forward()

    def reload_page(self):
        print("reload")
        current_view = self.tab_manager.currentWidget()
        if current_view:
            current_view.reload()

    def navigate_to_url(self):
        current_view = self.tab_manager.currentWidget()
        if current_view:
            text = self.url_bar.text().strip()
            if not text.startswith(("http://", "https://")):
                text = "https://" + text
            current_view.setUrl(QUrl(text))

    def on_tab_changed(self, index: int):
        current_view = self.tab_manager.widget(index)
        if current_view:
            # Cập nhật ngay lập tức cho tab hiện tại
            self.update_url_bar(current_view.url())
            current_view.urlChanged.connect(self.update_url_bar)
            print("tab changed")

            # Cập nhật trạng thái ngôi sao
            self.update_bookmark_icon(current_view.url().toString())
            # Bắt sự kiện load xong để đổi ngôi sao (đề phòng web redirect đổi URL)
            current_view.loadFinished.connect(lambda: self.update_bookmark_icon(current_view.url().toString()))

    def show_bookmark_dialog(self):
        dialog = BookmarkDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            if hasattr(dialog, 'selected_url'):
                self.tab_manager.add_new_tab(dialog.selected_url)

    def update_url_bar(self, url: QUrl):
        # Chỉ cập nhật thanh URL nếu đây là tab người dùng đang nhìn thấy
        current_view = self.tab_manager.currentWidget()
        self.back_btn.setEnabled(current_view.history().canGoBack())
        self.forward_btn.setEnabled(current_view.history().canGoForward())
        if current_view : #and self.sender() == current_view
            self.url_bar.setText(url.toString())