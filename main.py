import ctypes
import os
import sys
from PyQt6.QtWidgets import QApplication
from ui.main_window import MainWindow
from database.db_core import init_db
from PyQt6.QtGui import QIcon

if __name__ == "__main__":
    # 1. Khởi tạo Database SQLite
    init_db()

    # Bắt buộc trên Windows để Taskbar hiện icon riêng thay vì icon Python mặc định
    if sys.platform == "win32":
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("mybrowser.app.1")

    app = QApplication(sys.argv)

    # Lấy đường dẫn tuyệt đối tới file icon (ví dụ: thư mục assets/icon.ico)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    icon_path = os.path.join(base_dir, "assets/icons", "app_icon.ico")
    app.setWindowIcon(QIcon(icon_path))

    window = MainWindow()
    window.show()

    sys.exit(app.exec())