# Kế hoạch Triển khai: Ghi chép & Tóm tắt bằng Gemini

## Mục tiêu (Goal)
Bổ sung tính năng ghi nhật ký toàn bộ nội dung dịch thuật trong suốt phiên làm việc và tự động tóm tắt lại ý chính bằng mô hình `gemini-3.1-flash-lite` sau khi người dùng bấm nút Dừng (Stop).

## Đề xuất Thay đổi (Proposed Changes)

### 1. Phục hồi thư viện Gemini
#### [MODIFY] [requirements.txt](file:///c:/PROJETCS/Pipo%20Live%20Translate/requirements.txt)
- Thêm lại thư viện `google-genai` để có thể kết nối với API của Google lúc tóm tắt.

### 2. Giao diện Cài đặt (Settings UI)
#### [MODIFY] [src/settings_window.py](file:///c:/PROJETCS/Pipo%20Live%20Translate/src/settings_window.py)
- **Thêm Checkbox:** `[x] Tự động Ghi chép & Tóm tắt hội thoại`.
- **Phục hồi ô Gemini Key:** Đổi tên nhãn thành "Gemini API Key (Dùng để Tóm tắt nội dung)". 
  - Chỉ khi Checkbox Tóm tắt được đánh dấu thì ô nhập Key này mới yêu cầu bắt buộc (Required).
- **Thêm nút:** `Mở thư mục Lịch sử` giúp người dùng truy cập nhanh vào thư mục chứa các file ghi chép.

### 3. Module Ghi chép & Tóm tắt
#### [NEW] [src/logger_summarizer.py](file:///c:/PROJETCS/Pipo%20Live%20Translate/src/logger_summarizer.py)
Tạo một module mới chuyên biệt cho tác vụ này:
- **`SessionLogger`**: Tạo file `records/Session_YYYYMMDD_HHMMSS.md`. Cung cấp hàm `append_line(source, target)` để nối thêm nội dung trong lúc Live.
- **`generate_summary()`**: Đọc toàn bộ file `.md` vừa ghi, gọi API qua `google.genai` sử dụng model `gemini-3.1-flash-lite` với Prompt yêu cầu tóm tắt ý chính thành các gạch đầu dòng ngắn gọn. Sau đó nối bản tóm tắt vào cuối file `.md`.

### 4. Cập nhật Nhạc trưởng (Pipeline Manager)
#### [MODIFY] [src/pipeline_manager.py](file:///c:/PROJETCS/Pipo%20Live%20Translate/src/pipeline_manager.py)
- **Lúc khởi tạo:** Nhận thêm tham số `enable_summary` và `gemini_key`.
- **Trong vòng lặp Dịch thuật:** Nếu có câu dịch hoàn chỉnh (`is_final=True`), gọi `logger.append_line()`.
- **Lúc tắt (Stop):** Thay vì tắt phụt luôn, chạy bất đồng bộ hàm `generate_summary()` để AI làm việc vài giây rồi mới báo hoàn tất. Gửi tín hiệu (Signal) về UI để báo "Đã lưu bản tóm tắt!".

#### [MODIFY] [main.py](file:///c:/PROJETCS/Pipo%20Live%20Translate/main.py)
- Lưu lại cấu hình Checkbox Tóm tắt và Gemini Key xuống file `config.json` để lần sau mở app tự động ghi nhớ.

---

## Xác nhận (Verification)
1. **Bạn có đồng ý với Cấu trúc file log như sau không?**
   ```markdown
   # Bản ghi âm ngày 17/06/2026

   ## Nội dung chi tiết
   - **[00:01]** (EN): Hello everyone -> (VI): Xin chào mọi người
   - **[00:05]** (EN): Welcome to the podcast -> (VI): Chào mừng đến với podcast

   ---
   ## 📝 AI TÓM TẮT (Gemini-3.1-Flash-Lite)
   - Người nói chào mừng khán giả.
   - Chủ đề của podcast hôm nay là...
   ```
2. Nếu bạn đồng ý với kế hoạch và định dạng này, hãy phản hồi để tôi tiến hành sửa code!
