# Hướng dẫn sử dụng: Pipo Live Translate Desktop

Tuyệt vời! Toàn bộ tính năng cốt lõi của dự án Pipo Live Translate đã được lập trình xong dựa theo đúng bản Kế hoạch Triển khai. Dưới đây là hướng dẫn chi tiết về những gì đã được xây dựng và cách bạn có thể vận hành ứng dụng.

## 🏗️ Cấu trúc Code (Architecture)

Dự án được chia làm các module độc lập để dễ bảo trì và nâng cấp sau này:

1. `src/audio_capture.py`: Sử dụng công nghệ WASAPI Loopback để chặn (intercept) luồng âm thanh kỹ thuật số trực tiếp từ loa/tai nghe mà không cần micro, đảm bảo âm thanh sạch 100%.
2. `src/stt_client.py`: Tích hợp với **Deepgram API** qua WebSocket. Có khả năng đẩy raw PCM audio liên tục và nhận kết quả văn bản theo thời gian thực với độ trễ cực thấp (~300ms).
3. `src/translator.py`: Đóng vai trò làm phiên dịch viên (Live Translator) nhờ sức mạnh của mô hình AI **Gemini 3.5 Flash**, được cung cấp System Prompt đặc biệt để dịch tự nhiên theo văn cảnh họp hành.
4. `src/pipeline_manager.py`: Bộ脑 trung tâm (Orchestrator) chạy trên luồng nền (QThread). Nó quản lý tính năng **VAD** (Voice Activity Detection - Tự động bỏ qua đoạn im lặng để tiết kiệm API) và xử lý logic luồng dữ liệu (Chunking vs Streaming).
5. `src/subtitle_window.py` & `src/settings_window.py`: Giao diện người dùng bằng **PyQt6**, hỗ trợ trong suốt, kéo thả mượt mà.
6. `main.py`: File khởi chạy toàn bộ chương trình, đảm nhiệm quản lý việc lưu cài đặt của bạn.

## 🚀 Cách chạy Ứng dụng

**Các bước chạy thủ công trên Terminal / PowerShell:**
1. Mở Terminal / PowerShell trong thư mục dự án `c:\PROJETCS\Pipo Live Translate`.
2. Kích hoạt môi trường ảo: 
   ```powershell
   .\venv\Scripts\activate
   ```
3. Cài đặt tất cả các thư viện cần thiết:
   ```powershell
   pip install -r requirements.txt
   ```
4. Chạy file khởi động chính: 
   ```powershell
   python main.py
   ```

## ⚙️ Lần đầu sử dụng (Cấu hình BYOK)

Ứng dụng của chúng ta sử dụng kiến trúc BYOK (Bring Your Own Key) để bạn không tốn bất kỳ chi phí nào khi vận hành cá nhân. Khi giao diện Cài đặt (Settings) hiện lên lần đầu tiên, bạn hãy làm theo các bước:

1. **Lấy Deepgram STT Key:** Truy cập [Deepgram Console](https://console.deepgram.com/) tạo tài khoản để lấy API Key (Tài khoản mới được tặng $200 miễn phí tương đương hàng ngàn giờ họp).
2. **Lấy Gemini Translation Key:** Truy cập [Google AI Studio](https://aistudio.google.com/) để lấy Gemini API Key miễn phí.
3. Dán hai mã khóa đó vào các ô trống trong giao diện Tool. Tool sẽ tự động lưu lại vào file `config.json` để bạn không bao giờ phải nhập lại ở các lần họp sau.

> **Mẹo sử dụng hiệu quả:** 
> - Bạn có thể chuyển đổi linh hoạt giữa chế độ **Chunking** (dịch chuẩn ngữ pháp, nên dùng cho các buổi họp quan trọng) và **Streaming** (nhanh nhất có thể, dịch đuổi từng từ).
> - Khi cửa sổ phụ đề neon hiện lên, bạn có thể **dùng chuột kéo thả** nó đặt ở dưới cùng màn hình (trên nền thanh taskbar) để không bao giờ bị che mất nội dung chia sẻ màn hình trong cuộc họp.
