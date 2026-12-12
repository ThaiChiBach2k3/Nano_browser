# ai_rag/page_agent.py
import hashlib
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.tools import tool
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.agents import create_agent

import os
from dotenv import load_dotenv,find_dotenv

# Nạp toàn bộ biến từ tệp .env vào biến môi trường
load_dotenv(find_dotenv())

openai_key = os.getenv("OPENAI_API_KEY")

if not openai_key:
    raise ValueError("Chưa cấu hình OPENAI_API_KEY trong tệp .env")


SYSTEM_PROMPT = (
    "Bạn là trợ lý AI chuyên hỏi đáp về trang web người dùng đang mở. "
    "Chỉ trả lời dựa trên nội dung trang web thông qua các tool được cung cấp. "
    "Với câu hỏi tổng quan hoặc tóm tắt, hãy gọi get_page_overview. "
    "Với câu hỏi chi tiết về một ý cụ thể trên trang, hãy gọi search_page_content. "
    "Nếu thông tin không có trên trang, hãy nói rõ là trang hiện tại không đề cập. "
    "Trả lời ngắn gọn, rõ ràng bằng tiếng Việt."
    "hãy viết câu trả lời dưới dạng html (đừng bọc nó trong ```html ```)"
)


class CurrentPageAgent:
    def __init__(self):
        self.model = ChatOpenAI(
            model="gpt-4o-mini",
            api_key=openai_key,
            temperature=0.2,
        )
        self.embeddings = OpenAIEmbeddings(
            model="text-embedding-3-small",
            api_key=openai_key,
        )
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
        )
        # Cache vector store để không phải tạo lại embedding khi hỏi nhiều câu trên cùng 1 trang
        self._cached_signature = None
        self._vector_store = None

    def _get_or_build_vector_store(self, url: str, text: str) -> InMemoryVectorStore | None:
        if not text.strip():
            return None

        text_hash = hashlib.md5(text.encode("utf-8")).hexdigest()
        signature = f"{url}::{text_hash}"

        if self._cached_signature != signature:
            chunks = self.splitter.split_text(text)
            self._vector_store = InMemoryVectorStore.from_texts(
                texts=chunks,
                embedding=self.embeddings,
            )
            self._cached_signature = signature

        return self._vector_store

    def ask(self, chat_history: list[dict], page_context: dict) -> str:
        """
        page_context: {"url": str, "title": str, "text": str}
        """
        url = page_context.get("url", "")
        title = page_context.get("title", "")
        text = page_context.get("text", "")

        vector_store = self._get_or_build_vector_store(url, text)

        @tool
        def get_page_overview() -> str:
            """Lấy tiêu đề, URL và phần nội dung mở đầu của trang web hiện tại."""
            if not text:
                return f"Tiêu đề: {title}\nURL: {url}\nTrang không có nội dung văn bản."
            return f"Tiêu đề: {title}\nURL: {url}\n\nNội dung đầu trang:\n{text[:4000]}"

        @tool
        def search_page_content(query: str) -> str:
            """Tìm kiếm các đoạn văn bản liên quan nhất trong trang web hiện tại bằng RAG."""
            if not vector_store:
                return "Trang hiện tại không có nội dung để tìm kiếm."
            docs = vector_store.similarity_search(query, k=4)
            return "\n\n---\n\n".join(doc.page_content for doc in docs)

        agent = create_agent(
            model=self.model,
            tools=[get_page_overview, search_page_content],
            system_prompt=SYSTEM_PROMPT,
        )

        result = agent.invoke({"messages": chat_history})
        last_msg = result["messages"][-1]
        return str(getattr(last_msg, "text", None) or last_msg.content)