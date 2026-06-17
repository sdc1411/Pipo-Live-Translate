# Kế hoạch Nâng cấp: Đa Ngôn Ngữ & Làm sạch Giao diện

## 1. Vấn đề hiện tại
1. Khung giao diện Setting hiện vẫn còn chừa chỗ nhập API Key Gemini (không còn cần thiết).
2. Mô hình `MarianMT` (Helsinki-NLP) mà chúng ta vừa tích hợp **CHỈ** được thiết kế để dịch 1-1 (Ví dụ: Chỉ dịch đúng Tiếng Anh -> Tiếng Việt). Kho dữ liệu của họ không hỗ trợ tốt Tiếng Hàn (ko) và Tiếng Thái (th).

## 2. Giải pháp: Chuyển sang NLLB-200 của Meta
Để đáp ứng yêu cầu chọn linh hoạt nhiều ngôn ngữ đích (Việt, Anh, Trung, Hàn, Nhật, Thái), chúng ta cần một mô hình Dịch thuật Đa ngôn ngữ (Multilingual). 
Lựa chọn tối ưu nhất hiện nay cho Local AI là mô hình **`facebook/nllb-200-distilled-600M`** (No Language Left Behind) của Meta (Facebook).

> [!WARNING]
> Mô hình NLLB-200 cực kỳ thông minh và hỗ trợ 200 ngôn ngữ, nhưng dung lượng của nó rơi vào khoảng **~1.2 GB** (nặng hơn MarianMT 4 lần). Ở lần chạy đầu tiên, bạn sẽ phải đợi khoảng 2-3 phút để tải mô hình này về máy. Bù lại chất lượng dịch của nó xuất sắc hơn MarianMT rất nhiều!

## 3. Chi tiết Thay đổi (Proposed Changes)

### 3.1 Giao diện (UI)
#### [MODIFY] [src/settings_window.py](file:///c:/PROJETCS/Pipo%20Live%20Translate/src/settings_window.py)
- **Xóa bỏ hoàn toàn** nhóm nhập Gemini API Key.
- Thêm một `QComboBox` mới cho phép chọn "Ngôn ngữ phụ đề (Đầu ra)":
  - Tiếng Việt (vie_Latn)
  - Tiếng Anh (eng_Latn - Giữ nguyên không dịch)
  - Tiếng Trung Quốc (zho_Hans)
  - Tiếng Hàn Quốc (kor_Hang)
  - Tiếng Nhật Bản (jpn_Jpan)
  - Tiếng Thái Lan (tha_Thai)

### 3.2 Nhạc trưởng Điều phối
#### [MODIFY] [src/pipeline_manager.py](file:///c:/PROJETCS/Pipo%20Live%20Translate/src/pipeline_manager.py)
- Cập nhật hàm khởi tạo để nhận tham số `target_lang` từ Settings.
- Truyền `target_lang` vào hàm `translate()` để hệ thống biết cần phải dịch ra ngôn ngữ nào.

### 3.3 Động cơ Dịch thuật (Translator)
#### [MODIFY] [src/translator.py](file:///c:/PROJETCS/Pipo%20Live%20Translate/src/translator.py)
- Thay thế bộ công cụ `MarianMT` thành `AutoModelForSeq2SeqLM` của kiến trúc NLLB.
- Áp dụng cấu hình mã ngôn ngữ đặc biệt của NLLB (ví dụ: `vie_Latn` cho tiếng Việt).
- Giữ nguyên bộ lọc chống lặp từ (Anti-Repetition) để đảm bảo chất lượng.

---

## 4. Open Questions (Cần bạn xác nhận)
Việc sử dụng mô hình NLLB 1.2GB sẽ ngốn thêm khoảng 1GB RAM máy tính của bạn khi chạy ngầm. Máy tính của bạn có đủ RAM trống không? Nếu bạn đồng ý với sự đánh đổi này để lấy khả năng dịch đa ngôn ngữ xịn xò, hãy báo cho tôi biết để tôi tiến hành sửa code nhé!
