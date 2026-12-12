# Cập nhật trong file ui/main_window.py
from PyQt6.QtCore import QThread, pyqtSignal
from ai.llm_client import summarize_text

class AIWorker(QThread):
    # Khai báo một tín hiệu mang theo dữ liệu dạng chuỗi (string)
    finished = pyqtSignal(str)

    def __init__(self, text):
        super().__init__()
        self.text = text

    def run(self):
        # Hàm run() chạy ở một luồng độc lập, không làm đơ UI
        summary = summarize_text(self.text)
        # Bắn tín hiệu kèm kết quả về luồng chính
        self.finished.emit(summary)