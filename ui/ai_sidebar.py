# ui/ai_sidebar.py
from PyQt6.QtWidgets import (
    QDockWidget, QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QLineEdit, QPushButton, QLabel
)
from PyQt6.QtCore import QThread, pyqtSignal, Qt
from ai.page_agent import CurrentPageAgent
from ai.dom_parser import extract_clean_text


class PageAgentWorker(QThread):
    finished = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, agent: CurrentPageAgent, chat_history: list, page_context: dict):
        super().__init__()
        self.agent = agent
        self.chat_history = chat_history
        self.page_context = page_context

    def run(self):
        try:
            answer = self.agent.ask(self.chat_history, self.page_context)
            self.finished.emit(answer)
        except Exception as e:
            self.error.emit(str(e))


class AISidebar(QDockWidget):
    def __init__(self, tab_manager, parent=None):
        super().__init__("🤖 Hỏi đáp trang này", parent)
        self.tab_manager = tab_manager
        self.agent = CurrentPageAgent()
        self.chat_history = []

        self.setAllowedAreas(
            Qt.DockWidgetArea.RightDockWidgetArea | Qt.DockWidgetArea.LeftDockWidgetArea
        )
        self.setup_ui()

    def setup_ui(self):
        container = QWidget()
        layout = QVBoxLayout(container)

        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        layout.addWidget(self.chat_display)

        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: gray; font-style: italic;")
        layout.addWidget(self.status_label)

        input_layout = QHBoxLayout()
        self.input_box = QLineEdit()
        self.input_box.setPlaceholderText("Đặt câu hỏi về trang đang mở...")
        self.input_box.returnPressed.connect(self.on_send_clicked)

        self.send_btn = QPushButton("Gửi")
        self.send_btn.clicked.connect(self.on_send_clicked)

        self.clear_btn = QPushButton("Xóa")
        self.clear_btn.clicked.connect(self.clear_chat)

        input_layout.addWidget(self.input_box)
        input_layout.addWidget(self.send_btn)
        input_layout.addWidget(self.clear_btn)
        layout.addLayout(input_layout)

        self.setWidget(container)

    def clear_chat(self):
        self.chat_history.clear()
        self.chat_display.clear()
        self.status_label.setText("")

    def on_send_clicked(self):
        question = self.input_box.text().strip()
        current_view = self.tab_manager.currentWidget()
        if not question or not current_view:
            return

        self.input_box.clear()
        self.send_btn.setEnabled(False)
        self.status_label.setText("Đang đọc trang và tìm câu trả lời...")
        self.chat_display.append(f"<b>Bạn:</b> {question}")
        self.chat_history.append({"role": "user", "content": question})

        extract_clean_text(
            current_view,
            lambda text: self._start_worker(
                {
                    "url": current_view.url().toString(),
                    "title": current_view.title(),
                    "text": text or "",
                }
            ),
        )

    def _start_worker(self, page_context: dict):
        self.worker = PageAgentWorker(self.agent, list(self.chat_history), page_context)
        self.worker.finished.connect(self.on_finished)
        self.worker.error.connect(self.on_error)
        self.worker.start()

    def on_finished(self, answer: str):
        self.chat_history.append({"role": "assistant", "content": answer})
        self.chat_display.append(f"<b>AI:</b> {answer}<br>")
        self.status_label.setText("")
        self.send_btn.setEnabled(True)

    def on_error(self, err_msg: str):
        self.chat_display.append(f"<span style='color:red;'><b>Lỗi:</b> {err_msg}</span><br>")
        self.status_label.setText("")
        self.send_btn.setEnabled(True)