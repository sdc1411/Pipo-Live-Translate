# Tích hợp Dịch thuật Local (MarianMT - Helsinki-NLP)

Mục tiêu của kế hoạch này là gỡ bỏ sự phụ thuộc vào Gemini API và chuyển sang sử dụng mô hình dịch thuật chạy 100% offline trên máy tính của bạn (Local Translation). Mô hình được chọn là **MarianMT** (`Helsinki-NLP/opus-mt-en-vi`), hoàn toàn hỗ trợ dịch từ Tiếng Anh sang Tiếng Việt.

## Trả lời câu hỏi của bạn
**Có, thư viện này có hỗ trợ Tiếng Việt.** Nhóm nghiên cứu Helsinki-NLP đã huấn luyện một mô hình chuyên biệt tên là `opus-mt-en-vi` chỉ để dịch từ tiếng Anh (en) sang tiếng Việt (vi). Nó cực kỳ nhẹ gọn và chạy rất nhanh trên CPU.

> [!WARNING]
> **Yêu cầu về môi trường:** Để chạy mô hình Local, chúng ta sẽ phải cài đặt thêm thư viện lõi là `torch` (PyTorch) và `transformers`. Thư viện `torch` có dung lượng cài đặt khá nặng (khoảng ~2GB) nên sẽ tốn chút thời gian để tải về ở lần đầu tiên.
> Bản thân file mô hình dịch thuật `opus-mt-en-vi` thì nhẹ (khoảng ~300MB) và sẽ tự động tải xuống ở lần đầu chạy App.

## Proposed Changes (Chi tiết thay đổi)

### 1. Cập nhật Thư viện (Dependencies)
#### [MODIFY] [requirements.txt](file:///c:/PROJETCS/Pipo%20Live%20Translate/requirements.txt)
Thêm `transformers` và `torch` vào danh sách.

### 2. Module Dịch thuật (Translator)
#### [MODIFY] [src/translator.py](file:///c:/PROJETCS/Pipo%20Live%20Translate/src/translator.py)
- Thay thế `GeminiTranslator` bằng `LocalTranslator`.
- Sử dụng `MarianMTModel` và `MarianTokenizer` từ Hugging Face.
- Logic dịch thuật sẽ được thực thi trực tiếp trên RAM/CPU của bạn mà không cần gửi dữ liệu qua mạng internet.

### 3. Orchestration & Settings
#### [MODIFY] [src/pipeline_manager.py](file:///c:/PROJETCS/Pipo%20Live%20Translate/src/pipeline_manager.py)
- Sửa lại phần khởi tạo `translator = LocalTranslator()`.
- Chế độ debounce (chống spam rate limit) sẽ được nới lỏng hoặc loại bỏ vì khi chạy local, bạn không còn bị giới hạn request/phút nữa.

#### [MODIFY] [src/settings_window.py](file:///c:/PROJETCS/Pipo%20Live%20Translate/src/settings_window.py)
- Vô hiệu hóa hoặc ẩn đi ô nhập Gemini API Key (do chúng ta không cần dùng tới nữa).

---

## Verification Plan
1. **Lệnh cài đặt:** Tôi sẽ chạy ngầm lệnh `pip install torch transformers` giúp bạn.
2. **Khởi chạy lần đầu:** Khi bấm "Start", App có thể sẽ hơi đứng vài giây ở lần chạy đầu tiên để tải file mô hình 300MB từ kho Hugging Face về máy.
3. **Test thực tế:** Mở lại video YouTube và kiểm chứng chất lượng dịch thuật của MarianMT xem nó có sát nghĩa và đủ nhanh so với Gemini không.
