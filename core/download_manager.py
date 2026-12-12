# core/download_manager.py
import os
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QProgressBar, QPushButton, QFileDialog, QScrollArea)
from PyQt6.QtWebEngineCore import QWebEngineDownloadRequest
from PyQt6.QtCore import Qt


class DownloadItem(QWidget):
    """Giao diện thu nhỏ hiển thị tiến độ của một file cụ thể."""

    def __init__(self, download_request: QWebEngineDownloadRequest, parent=None):
        super().__init__(parent)
        self.request = download_request
        self.setup_ui()
        self.connect_signals()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)

        # Hàng 1: Tên file và trạng thái
        info_layout = QHBoxLayout()
        self.filename_label = QLabel(
            os.path.basename(self.request.downloadDirectory() + "/" + self.request.downloadFileName()))
        self.status_label = QLabel("Đang tải...")
        info_layout.addWidget(self.filename_label)
        info_layout.addStretch()
        info_layout.addWidget(self.status_label)
        layout.addLayout(info_layout)

        # Hàng 2: Thanh tiến trình và Nút Hủy
        progress_layout = QHBoxLayout()
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        progress_layout.addWidget(self.progress_bar)

        self.btn_cancel = QPushButton("Hủy")
        self.btn_cancel.clicked.connect(self.cancel_download)
        progress_layout.addWidget(self.btn_cancel)

        layout.addLayout(progress_layout)

    def connect_signals(self):
        # Lắng nghe tiến trình tải
        self.request.receivedBytesChanged.connect(self.update_progress)
        self.request.stateChanged.connect(self.on_state_changed)

    def update_progress(self):
        if self.request.totalBytes() > 0:
            percent = int((self.request.receivedBytes() / self.request.totalBytes()) * 100)
            self.progress_bar.setValue(percent)

    def on_state_changed(self, state):
        if state == QWebEngineDownloadRequest.DownloadState.DownloadCompleted:
            self.status_label.setText("Hoàn tất")
            self.progress_bar.setValue(100)
            self.btn_cancel.setEnabled(False)
        elif state == QWebEngineDownloadRequest.DownloadState.DownloadCancelled:
            self.status_label.setText("Đã hủy")
        elif state == QWebEngineDownloadRequest.DownloadState.DownloadInterrupted:
            self.status_label.setText("Lỗi/Gián đoạn")

    def cancel_download(self):
        self.request.cancel()


class DownloadManager(QWidget):
    """Cửa sổ chính quản lý toàn bộ các tải xuống."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Quản lý Tải xuống")
        self.resize(400, 300)

        self.layout = QVBoxLayout(self)
        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        #self.layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Tiêu đề trống khi chưa có file
        self.empty_label = QLabel("Chưa có lượt tải nào.")
        self.scroll_area.setWidget(self.empty_label)
        self.layout.addWidget(self.scroll_area)

    def handle_download_request(self, request: QWebEngineDownloadRequest):
        """Hàm hứng tín hiệu từ WebEngineProfile khi có link tải file."""
        self.empty_label.hide()

        # Lấy tên file đề xuất
        suggested_name = request.downloadFileName()

        # Mở hộp thoại để người dùng chọn nơi lưu file
        save_path, _ = QFileDialog.getSaveFileName(
            self,
            "Lưu file tải xuống",
            os.path.join(os.path.expanduser("~"), "Downloads", suggested_name)
        )

        if save_path:
            # Tách thư mục và tên file để gán lại cho request
            directory = os.path.dirname(save_path)
            filename = os.path.basename(save_path)

            request.setDownloadDirectory(directory)
            request.setDownloadFileName(filename)

            # Khởi tạo giao diện theo dõi tiến độ
            item = DownloadItem(request)
            self.layout.addWidget(item)

            # Cho phép tải
            request.accept()

            # Tự động hiện cửa sổ Download lên
            self.show()