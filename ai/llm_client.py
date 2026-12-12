# ai/llm_client.py
from google import genai

import os
from dotenv import load_dotenv,find_dotenv

# Nạp toàn bộ biến từ tệp .env vào biến môi trường
load_dotenv(find_dotenv())

gemini_key = os.getenv("GEMINI_API_KEY")

if not gemini_key:
    raise ValueError("Chưa cấu hình GEMINI_API_KEY trong tệp .env")

client = genai.Client(api_key=gemini_key)


def summarize_text(text: str) -> str | None:
    """Gửi văn bản lên Gemini để tóm tắt."""
    # Giới hạn ký tự để tránh lỗi vượt quá context window của API
    max_chars = 4000000 # 4 triệu ký tự
    if len(text) > max_chars:
        text = text[:max_chars] + "..."

    prompt = f"Hãy tóm tắt nội dung chính của trang web sau bằng tiếng Việt, trình bày ngắn gọn trong 3-5 ý chính (gạch đầu dòng, trả kết quả dưới dạng html):\n\n{text}"

    try:
        print("đang hỏi Gemini")
        interaction = client.interactions.create(
            model="gemini-3.1-flash-lite",
            input= prompt
        )
        return interaction.output_text
    except Exception as e:
        return f"Đã xảy ra lỗi khi gọi AI: {str(e)}"