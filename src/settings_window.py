from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QComboBox, QPushButton, QMessageBox, QGroupBox, QCheckBox)
import os
from PyQt6.QtCore import pyqtSignal

class SettingsWindow(QWidget):
    """
    Cửa sổ Cài đặt chính của ứng dụng.
    Nơi người dùng nhập API Keys (BYOK), cấu hình ngôn ngữ, và điều khiển Start/Stop.
    """
    # Phát tín hiệu khi user bấm Start/Stop để Main Application xử lý
    start_requested = pyqtSignal(dict)
    stop_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pipo Live Translate - Settings")
        self.resize(450, 420)
        self.initUI()
        
    def initUI(self):
        layout = QVBoxLayout()
        
        # 1. Nhóm API Keys (BYOK)
        api_group = QGroupBox("API Keys (Bring Your Own Key)")
        api_layout = QVBoxLayout()
        
        self.deepgram_input = QLineEdit()
        self.deepgram_input.setPlaceholderText("Nhập Deepgram API Key...")
        self.deepgram_input.setEchoMode(QLineEdit.EchoMode.Password) # Ẩn key đi như password
        api_layout.addWidget(QLabel("Deepgram API Key (Bắt buộc dùng cho STT):"))
        api_layout.addWidget(self.deepgram_input)
        
        self.gemini_input = QLineEdit()
        self.gemini_input.setPlaceholderText("Nhập Gemini API Key (Bắt buộc nếu bật Tóm tắt)...")
        self.gemini_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.gemini_input.setEnabled(False) # Mặc định tắt, chỉ bật khi tích Checkbox
        api_layout.addWidget(QLabel("Gemini API Key (Dùng cho Tóm tắt):"))
        api_layout.addWidget(self.gemini_input)
        
        api_group.setLayout(api_layout)
        layout.addWidget(api_group)
        
        # 2. Nhóm Cấu hình Dịch thuật
        config_group = QGroupBox("Cấu hình Dịch thuật")
        config_layout = QVBoxLayout()
        
        self.lang_combo = QComboBox()
        self.lang_combo.addItems([
            "en-US (Tiếng Anh)", 
            "zh-CN (Tiếng Trung)", 
            "ko-KR (Tiếng Hàn)", 
            "ja-JP (Tiếng Nhật)"
        ])
        config_layout.addWidget(QLabel("Ngôn ngữ Nguồn (Người nói):"))
        config_layout.addWidget(self.lang_combo)
        
        self.target_lang_combo = QComboBox()
        self.target_lang_combo.addItems([
            "vie_Latn (Tiếng Việt)",
            "eng_Latn (Tiếng Anh - Bỏ qua dịch)",
            "zho_Hans (Tiếng Trung Quốc)",
            "kor_Hang (Tiếng Hàn Quốc)",
            "jpn_Jpan (Tiếng Nhật Bản)",
            "tha_Thai (Tiếng Thái Lan)"
        ])
        config_layout.addWidget(QLabel("Ngôn ngữ Đích (Phụ đề đầu ra):"))
        config_layout.addWidget(self.target_lang_combo)
        
        self.mode_combo = QComboBox()
        self.mode_combo.addItems([
            "Chunking (Dịch theo từng câu - Chuẩn ngữ pháp, khuyên dùng)", 
            "Streaming (Dịch liên tục từng từ - Độ trễ thấp nhất)"
        ])
        config_layout.addWidget(QLabel("Chế độ dịch:"))
        config_layout.addWidget(self.mode_combo)
        
        config_group.setLayout(config_layout)
        layout.addWidget(config_group)
        
        # 3. Tính năng mở rộng
        extra_group = QGroupBox("Tính năng Ghi chép")
        extra_layout = QVBoxLayout()
        
        self.summary_cb = QCheckBox("Tự động Ghi chép & Tóm tắt hội thoại khi kết thúc")
        self.summary_cb.stateChanged.connect(self.on_summary_toggled)
        extra_layout.addWidget(self.summary_cb)
        
        self.history_btn = QPushButton("📂 Mở thư mục Lịch sử")
        self.history_btn.clicked.connect(self.open_history_folder)
        extra_layout.addWidget(self.history_btn)
        
        extra_group.setLayout(extra_layout)
        layout.addWidget(extra_group)
        
        # 4. Trạng thái và Nút điều khiển
        self.status_label = QLabel("Trạng thái: Chờ thiết lập...")
        self.status_label.setStyleSheet("color: #444444; font-style: italic; margin-top: 10px;")
        layout.addWidget(self.status_label)
        
        btn_layout = QHBoxLayout()
        self.start_btn = QPushButton("BẮT ĐẦU (Start)")
        self.start_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; padding: 12px; border-radius: 5px;")
        self.start_btn.clicked.connect(self.on_start)
        
        self.stop_btn = QPushButton("DỪNG LẠI (Stop)")
        self.stop_btn.setStyleSheet("background-color: #f44336; color: white; font-weight: bold; padding: 12px; border-radius: 5px;")
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self.on_stop)
        
        btn_layout.addWidget(self.start_btn)
        btn_layout.addWidget(self.stop_btn)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)

    def on_summary_toggled(self, state):
        # 2 = Checked, 0 = Unchecked
        is_checked = (state == 2)
        self.gemini_input.setEnabled(is_checked)

    def open_history_folder(self):
        records_path = os.path.join(os.getcwd(), "records")
        if not os.path.exists(records_path):
            os.makedirs(records_path)
        os.startfile(records_path)

    def on_start(self):
        """Xử lý sự kiện bấm Bắt Đầu"""
        d_key = self.deepgram_input.text().strip()
        g_key = self.gemini_input.text().strip()
        is_summary = self.summary_cb.isChecked()
        
        # Error handling cơ bản
        if not d_key:
            QMessageBox.warning(self, "Thiếu thông tin", "Vui lòng nhập Deepgram API Key (để dùng cho Speech-to-Text) trước khi bắt đầu!")
            return
            
        if is_summary and not g_key:
            QMessageBox.warning(self, "Thiếu thông tin", "Bạn đã bật tính năng Tóm tắt, vui lòng nhập Gemini API Key!")
            return
            
        lang = self.lang_combo.currentText().split(" ")[0]
        target_lang = self.target_lang_combo.currentText().split(" ")[0]
        mode = "streaming" if "Streaming" in self.mode_combo.currentText() else "chunking"
        
        # Khóa giao diện input
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.deepgram_input.setEnabled(False)
        self.lang_combo.setEnabled(False)
        self.target_lang_combo.setEnabled(False)
        self.mode_combo.setEnabled(False)
        
        # Emit signal kèm config dictionary
        self.start_requested.emit({
            "deepgram_key": d_key,
            "gemini_key": g_key,
            "enable_summary": is_summary,
            "source_lang": lang,
            "target_lang": target_lang,
            "mode": mode
        })

    def on_stop(self):
        """Xử lý sự kiện bấm Dừng Lại"""
        # Mở khóa giao diện input
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.deepgram_input.setEnabled(True)
        self.lang_combo.setEnabled(True)
        self.target_lang_combo.setEnabled(True)
        self.mode_combo.setEnabled(True)
        
        self.stop_requested.emit()

    def update_status(self, text: str):
        self.status_label.setText(f"Trạng thái: {text}")
        
    def show_error(self, err_msg: str):
        """Hiển thị popup lỗi tinh tế (Error Handling)"""
        QMessageBox.critical(self, "Lỗi Hệ Thống", err_msg)
        self.on_stop() # Gặp lỗi thì tự reset UI về trạng thái Stop
