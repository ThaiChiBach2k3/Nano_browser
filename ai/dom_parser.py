# ai/dom_parser.py

# Đoạn mã JavaScript để dọn dẹp DOM
EXTRACT_JS = """
(function() {
    // 1. Tạo một bản sao của body để khi xóa các thẻ rác không làm hỏng giao diện trang đang xem
    let clone = document.body.cloneNode(true);

    // 2. Định nghĩa các thẻ không chứa nội dung ngữ nghĩa cho AI (rác)
    let badTags = ['script', 'style', 'nav', 'header', 'footer', 'aside', 'iframe', 'noscript', 'canvas', 'svg', 'form'];

    badTags.forEach(tag => {
        let elements = clone.querySelectorAll(tag);
        elements.forEach(el => el.remove());
    });

    // 3. Sử dụng innerText (thay vì textContent) vì nó giữ lại các ngắt dòng tự nhiên 
    // và bỏ qua các element bị ẩn (display: none)
    let cleanText = clone.innerText.trim();

    // 4. Xóa bớt các khoảng trắng và dòng trống liên tiếp để tối ưu token cho AI
    cleanText = cleanText.replace(/\\n\\s*\\n/g, '\\n');

    return cleanText;
})();
"""


def extract_clean_text(web_view, callback):
    """
    Tiêm JavaScript vào QWebEngineView hiện tại.
    :param web_view: Đối tượng CustomWebEngineView đang hiển thị trang.
    :param callback: Hàm nhận kết quả text sau khi JS thực thi xong.
    """
    if web_view and web_view.page():
        # Lệnh này sẽ chạy JS và tự động gọi hàm callback(kết_quả)
        web_view.page().runJavaScript(EXTRACT_JS, callback)
