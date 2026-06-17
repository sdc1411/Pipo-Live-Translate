# Pipo Live Translate Desktop

Pipo Live Translate Desktop là một ứng dụng dịch thuật thời gian thực (Real-time Translation) dành cho máy tính (Windows). Ứng dụng giúp bạn nghe trực tiếp âm thanh từ máy tính (Youtube, Podcast, Zoom, Livestream) và hiển thị phụ đề dịch ngay trên màn hình dưới dạng chữ Neon trong suốt.

Dự án nổi bật với việc sử dụng mô hình Trí tuệ Nhân tạo đa ngôn ngữ **NLLB-200** của Meta chạy hoàn toàn Offline (Local) trên máy tính của bạn, kết hợp với sức mạnh Tóm tắt nội dung thông minh của **Google Gemini**.

## ✨ Tính năng Nổi bật
- **Thu âm Loopback (WASAPI):** Thu âm thanh hệ thống một cách chân thực nhất mà không cần qua Microphone.
- **Dịch Đa Ngôn Ngữ Offline (NLLB-200):** Hỗ trợ dịch ra Tiếng Việt, Tiếng Anh, Tiếng Trung, Hàn, Nhật, Thái. Logic dịch chạy 100% trên phần cứng máy tính.
- **Chế độ hiển thị Phụ đề thông minh:** Phụ đề hiển thị lớp phủ mờ trong suốt (Overlay) giúp bạn vừa đọc chữ vừa xem video không bị che khuất.
- **Thư ký ảo AI (Ghi chép & Tóm tắt):** Tự động ghi chép lại log hội thoại và gửi cho `gemini-3.1-flash-lite` để viết tóm tắt khi bạn kết thúc phiên học tập/làm việc.

## 🛠 Công nghệ sử dụng
- **Giao diện (UI):** PyQt6
- **Speech-to-Text:** Deepgram API (WebSocket)
- **Local Translation:** Hugging Face `transformers` (mô hình `facebook/nllb-200-distilled-600M`)
- **AI Summarization:** Google Gemini SDK (`google-genai`)
- **Audio Capture:** `pyaudiowpatch`

## 🚀 Cài đặt & Sử dụng

### Yêu cầu
- Python 3.10 trở lên.
- Nên có kết nối Internet (chỉ dùng cho Deepgram STT và Gemini Summarizer). 

### Cài đặt
1. Cài đặt các thư viện yêu cầu:
   ```bash
   pip install -r requirements.txt
   ```
2. Lưu ý: Lần đầu tiên chạy, ứng dụng sẽ tự động tải mô hình NLLB-200 (khoảng 1.2GB) từ máy chủ HuggingFace về máy bạn. Thời gian tải phụ thuộc vào tốc độ mạng.

### Chạy ứng dụng
```bash
python main.py
```
1. Khai báo **Deepgram API Key** (Dùng để bắt chữ từ âm thanh).
2. Chọn Ngôn ngữ Nguồn (Người nói) và Ngôn ngữ Đích (Bạn muốn hiển thị).
3. (Tuỳ chọn) Bật tính năng **Tự động Ghi chép & Tóm tắt** và điền **Gemini API Key**.
4. Nhấn **Bắt Đầu** và tận hưởng!

## 📂 Lịch sử (Records)
Nếu bạn bật tính năng Tóm tắt, tất cả file ghi chép sẽ được lưu dưới định dạng Markdown (`.md`) nằm trong thư mục `/records`.
