import os
import time
from datetime import datetime
import logging
try:
    from google import genai
except ImportError:
    genai = None

logger = logging.getLogger(__name__)

class SessionLogger:
    """
    Công cụ ghi chép lại toàn bộ quá trình dịch thuật và Tóm tắt bằng Gemini
    """
    def __init__(self, enable_summary: bool = False, gemini_key: str = ""):
        self.enable_summary = enable_summary
        self.gemini_key = gemini_key
        self.start_time = time.time()
        
        # Tạo thư mục records nếu chưa có
        self.records_dir = os.path.join(os.getcwd(), "records")
        os.makedirs(self.records_dir, exist_ok=True)
        
        # Khởi tạo file log
        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.filepath = os.path.join(self.records_dir, f"Session_{timestamp_str}.md")
        
        # Ghi Header
        with open(self.filepath, "w", encoding="utf-8") as f:
            f.write(f"# Bản ghi âm ngày {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n")
            f.write("## Nội dung chi tiết\n")
            
        logger.info(f"Đã tạo file ghi chép tại: {self.filepath}")

    def append_line(self, source_text: str, target_text: str):
        """Ghi nối tiếp một câu vào file"""
        if not source_text.strip():
            return
            
        elapsed = int(time.time() - self.start_time)
        mins, secs = divmod(elapsed, 60)
        time_str = f"[{mins:02d}:{secs:02d}]"
        
        line = f"- **{time_str}** (Gốc): {source_text} -> (Dịch): {target_text}\n"
        
        with open(self.filepath, "a", encoding="utf-8") as f:
            f.write(line)

    def generate_summary(self) -> str:
        """Đọc lại toàn bộ nội dung file và nhờ Gemini tóm tắt"""
        if not self.enable_summary or not self.gemini_key:
            return "Tính năng tóm tắt chưa được bật hoặc thiếu API Key."
            
        if genai is None:
            return "Lỗi: Thư viện google-genai chưa được cài đặt."

        try:
            # Đọc lại nội dung đã ghi
            with open(self.filepath, "r", encoding="utf-8") as f:
                content = f.read()

            # Ràng buộc model gemini-3.1-flash-lite theo yêu cầu
            client = genai.Client(api_key=self.gemini_key)
            prompt = (
                "Bạn là một trợ lý ảo chuyên nghiệp. Dưới đây là nội dung ghi chép (transcript) "
                "của một buổi hội thoại/podcast. Dựa vào nội dung gốc và bản dịch, "
                "hãy viết một đoạn tóm tắt ý chính súc tích, chia thành các gạch đầu dòng ngắn gọn.\n\n"
                f"Nội dung:\n{content}"
            )
            
            logger.info("Đang gửi yêu cầu tóm tắt tới Gemini-3.1-Flash-Lite...")
            response = client.models.generate_content(
                model="gemini-3.1-flash-lite",
                contents=prompt
            )
            summary_text = response.text
            
            # Ghi phần tóm tắt vào cuối file
            with open(self.filepath, "a", encoding="utf-8") as f:
                f.write("\n---\n")
                f.write("## 📝 AI TÓM TẮT (Gemini-3.1-Flash-Lite)\n")
                f.write(summary_text + "\n")
                
            return "Tóm tắt thành công!"
            
        except Exception as e:
            err_msg = f"Lỗi trong quá trình tóm tắt: {e}"
            logger.error(err_msg)
            return err_msg
