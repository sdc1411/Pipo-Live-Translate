from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QApplication
from PyQt6.QtCore import Qt, QPoint

class SubtitleWindow(QWidget):
    """
    Giao diện hiển thị phụ đề nổi.
    Đặc điểm: Không viền, Nền trong suốt, Luôn trên cùng, Có thể kéo thả.
    """
    def __init__(self):
        super().__init__()
        # Thiết lập cờ để cửa sổ không viền, nổi trên cùng và không cản trở taskbar
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | 
            Qt.WindowType.WindowStaysOnTopHint | 
            Qt.WindowType.Tool
        )
        # Bật nền trong suốt
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.initUI()
        self.old_pos = None # Lưu vị trí chuột để kéo thả

    def initUI(self):
        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(15, 15, 15, 15)
        self.setLayout(self.layout)

        # Label hiển thị chữ gốc (STT) - Chữ nhỏ màu xám
        self.original_label = QLabel("Waiting for audio...")
        self.original_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.original_label.setStyleSheet(self._get_label_style(size=14, color="#CCCCCC", bg_alpha=150))
        self.original_label.setWordWrap(True)
        
        # Label hiển thị chữ dịch (Tiếng Việt) - Chữ to màu neon nổi bật
        self.translated_label = QLabel("Sẵn sàng dịch thuật trực tiếp...")
        self.translated_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.translated_label.setStyleSheet(self._get_label_style(size=26, color="#00FFCC", is_bold=True, bg_alpha=200))
        self.translated_label.setWordWrap(True)

        self.layout.addWidget(self.original_label)
        self.layout.addWidget(self.translated_label)

        # Kích thước mặc định (Sẽ tự động co giãn)
        self.resize(800, 150)
        self._center_bottom()

    def _get_label_style(self, size, color, is_bold=False, bg_alpha=180):
        """Hàm helper tạo CSS Style cho chữ (Có nền mờ mờ bo góc cho dễ đọc)"""
        weight = "bold" if is_bold else "normal"
        return f"""
            QLabel {{
                color: {color};
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: {size}px;
                font-weight: {weight};
                background-color: rgba(0, 0, 0, {bg_alpha});
                border-radius: 10px;
                padding: 12px;
            }}
        """

    def update_text(self, original_text: str, translated_text: str):
        """Được gọi khi Pipeline bắn signal có text mới"""
        self.original_label.setText(original_text)
        self.translated_label.setText(translated_text)
        # Cho phép UI tự co giãn theo chiều dài chữ
        self.adjustSize()

    # --- Các hàm xử lý sự kiện Chuột để hỗ trợ KÉO THẢ cửa sổ ---
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.old_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self.old_pos is not None:
            delta = event.globalPosition().toPoint() - self.old_pos
            self.move(self.pos() + delta)
            self.old_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        self.old_pos = None

    def _center_bottom(self):
        """Căn giữa cửa sổ ở dưới đáy màn hình"""
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = screen.height() - self.height() - 80 # Cách taskbar 80px
        self.move(x, y)
