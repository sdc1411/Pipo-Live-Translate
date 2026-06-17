# Live Translation Subtitle Desktop App - Implementation Plan

Dự án nhằm xây dựng một ứng dụng Desktop (Windows) cung cấp phụ đề dịch thuật trực tiếp (Live Translation Subtitle) cho các cuộc họp trực tuyến. Ứng dụng sẽ thu âm thanh hệ thống, nhận diện giọng nói qua Cloud API, dịch sang tiếng Việt bằng Gemini API và hiển thị dưới dạng phụ đề nổi, trong suốt. Ứng dụng được thiết kế nhẹ, dễ dàng phân phối cho người dùng khác tải về sử dụng.

## 1. Công nghệ & Kiến trúc Hệ thống

### 1.1 Audio Capture (Thu âm thanh hệ thống)
*   **Công nghệ:** `pyaudiowpatch`
*   **Mô tả:** Thu âm thanh hệ thống (System Audio Loopback) bằng WASAPI trên Windows với độ trễ thấp, không cần cài Virtual Audio Cable. Hoạt động hoàn hảo với cả Loa ngoài và Tai nghe (Headphones).
*   **Cải tiến:** Hỗ trợ nhận diện và cho phép người dùng chọn lại thiết bị âm thanh (Audio Device) trong trường hợp họ cắm rút tai nghe khi đang họp.

### 1.2 Speech-to-Text (STT) - Cloud API
*   **Công nghệ:** **Deepgram API** (hoặc Google Cloud STT API) qua WebSockets.
*   **Mô tả:** Sử dụng Cloud API giúp ứng dụng cực kỳ nhẹ và chạy mượt trên mọi cấu hình máy tính. Deepgram API xử lý streaming audio qua websocket mang lại tốc độ cực nhanh (~300ms).
*   **Chiến lược chi phí (BYOK):** Ứng dụng sẽ áp dụng mô hình Bring Your Own Key (Người dùng tự nhập API Key của họ). Deepgram cung cấp $200 credit miễn phí khi đăng ký (đủ dùng hàng trăm giờ họp), giúp giải quyết hoàn toàn vấn đề chi phí server.

### 1.3 Translation (Dịch thuật) - Gemini API
*   **Công nghệ:** **Gemini 3.5 Flash API**
*   **Mô tả:** Cung cấp tốc độ xử lý nhanh, giá rẻ, và hiểu ngữ cảnh tốt. Hoạt động qua mô hình BYOK (Gemini có gói miễn phí dư sức cho nhu cầu cá nhân).
*   **Phương thức dịch (Có 2 tùy chọn cho người dùng):**
    *   **Tùy chọn 1: Streaming Mode (Liên tục):** Dịch liên tục ngay khi STT trả về từng đoạn văn bản chưa hoàn chỉnh. Độ trễ thấp nhất nhưng câu dịch có thể bị đảo ngữ pháp liên tục khi người nói thêm từ.
    *   **Tùy chọn 2: Chunking Mode (Theo câu):** Chờ người nói dứt một câu hoặc ngắt nhịp (tự động phát hiện qua STT) rồi mới dịch toàn bộ. Độ trễ cao hơn 1-3 giây nhưng ngữ pháp và độ chính xác dịch thuật cao hơn nhiều.

### 1.4 Giao diện UI (Overlay)
*   **Công nghệ:** **PyQt6**
*   **Đặc điểm giao diện:**
    *   Cửa sổ hiển thị phụ đề: Trong suốt (Transparent), Không viền (Frameless), Luôn nổi trên cùng (Always on Top).
    *   Chữ phụ đề: Kích thước lớn, màu sắc tương phản tốt, có viền đen (Outline) để dễ đọc.
    *   **Tương tác:** Cho phép người dùng **Kéo - Thả (Drag & Drop)** để di chuyển vị trí phụ đề tới bất cứ đâu trên màn hình.
    *   System Tray / Context Menu: Nơi chứa phần cài đặt (nhập API Keys, chọn chế độ dịch, chọn ngôn ngữ nguồn).

## 2. Kế hoạch Triển khai (Phased Implementation)

### Phase 1: Môi trường & Core Modules (Backend Logic)
1.  Khởi tạo dự án, cài đặt các thư viện cần thiết (`PyQt6`, `pyaudiowpatch`, `google-genai`, `websockets`, v.v.).
2.  Xây dựng module `audio_capture`: Lắng nghe WASAPI Loopback, xuất luồng PCM audio.
3.  Xây dựng module `stt_client`: Kết nối với Deepgram qua WebSocket, gửi luồng PCM và nhận lại text stream (kèm đánh dấu kết thúc câu/đoạn).
4.  Xây dựng module `translator`: Tích hợp Gemini API, hỗ trợ 2 chế độ (Streaming & Chunking).

### Phase 2: Ghép nối Pipeline (Orchestration)
1.  Tạo module `pipeline_manager` chạy trên thread riêng biệt (QThread).
2.  Quản lý luồng dữ liệu: Audio -> Deepgram STT -> Text buffer -> Gemini Translation -> Signal.
3.  Tích hợp **VAD (Voice Activity Detection) / Silence Skipping:** Bỏ qua các đoạn im lặng không gửi lên API để tiết kiệm tối đa dung lượng/chi phí.
4.  Xử lý logic cắt đoạn (chunking) hoặc luồng trực tiếp (streaming) dựa trên cài đặt.

### Phase 3: Giao diện Người dùng (UI Overlay & Settings)
1.  Tạo `subtitle_window.py`: Giao diện phụ đề chính (PyQt6). Override các sự kiện chuột để hỗ trợ kéo thả cửa sổ.
2.  Tạo `settings_window.py` hoặc System Tray menu để người dùng có thể nhập API Key (BYOK), chọn thiết bị Audio, chọn ngôn ngữ, và chế độ dịch.
3.  Kết nối các tín hiệu (Signals) từ `pipeline_manager` để update chữ trên `subtitle_window`.
4.  **Error Handling & Notification:** Thêm popup thông báo lỗi tinh tế (VD: "API Key không hợp lệ", "Mất kết nối mạng", "Không tìm thấy thiết bị âm thanh").

### Phase 4: Hoàn thiện & Đóng gói
1.  Thêm cơ chế lưu trữ cài đặt (lưu API Key vào file `.env` hoặc `config.json` local).
2.  Tối ưu hóa tài nguyên (quản lý bộ nhớ cho luồng audio và kết nối websocket).
3.  Viết tài liệu hướng dẫn (README) cách cài đặt và sử dụng.
4.  Đóng gói ứng dụng thành file thực thi `.exe` bằng `PyInstaller`.

## 3. Verification Plan (Xác minh)
*   **Test chạy thử:** Mở một video hội thoại tiếng Anh trên trình duyệt, khởi chạy ứng dụng để bắt STT và dịch.
*   **Test UI:** Thử nắm kéo cửa sổ phụ đề, kiểm tra chế độ hiển thị xuyên suốt (không bị ứng dụng khác đè lên).
*   **Test Modes:** Chuyển đổi qua lại giữa Streaming và Chunking mode để đảm bảo cả hai đều hoạt động ổn định.
