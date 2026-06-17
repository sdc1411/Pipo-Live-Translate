import sys
import os
import json
from PyQt6.QtWidgets import QApplication
from src.settings_window import SettingsWindow
from src.subtitle_window import SubtitleWindow
from src.pipeline_manager import PipelineManager
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

CONFIG_FILE = "config.json"

class PipoLiveTranslateApp:
    """
    Class điều phối toàn bộ vòng đời của ứng dụng.
    """
    def __init__(self):
        self.app = QApplication(sys.argv)
        
        self.settings_win = SettingsWindow()
        self.subtitle_win = SubtitleWindow()
        self.pipeline = None
        
        self._load_config()
        self._connect_signals()
        
    def _connect_signals(self):
        # Lắng nghe sự kiện từ giao diện cài đặt
        self.settings_win.start_requested.connect(self.start_pipeline)
        self.settings_win.stop_requested.connect(self.stop_pipeline)
        
    def _load_config(self):
        """Tải API Keys từ file config.json local (nếu có) để đỡ phải nhập lại nhiều lần"""
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.settings_win.deepgram_input.setText(data.get("deepgram_key", ""))
                    self.settings_win.gemini_input.setText(data.get("gemini_key", ""))
                    if data.get("enable_summary"):
                        self.settings_win.summary_cb.setChecked(True)
            except Exception as e:
                logger.error(f"Lỗi đọc file cấu hình: {e}")

    def _save_config(self, config_dict):
        """Lưu lại API Keys vào ổ cứng cho lần mở app sau"""
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump({
                    "deepgram_key": config_dict["deepgram_key"],
                    "gemini_key": config_dict.get("gemini_key", ""),
                    "enable_summary": config_dict.get("enable_summary", False)
                }, f)
        except Exception as e:
            logger.error(f"Lỗi lưu file cấu hình: {e}")

    def start_pipeline(self, config):
        """Khởi chạy công cụ dịch khi user bấm Start"""
        self._save_config(config)
        
        # Khởi tạo Thread Pipeline Manager
        self.pipeline = PipelineManager(
            deepgram_key=config["deepgram_key"],
            source_lang=config["source_lang"],
            target_lang=config["target_lang"],
            translation_mode=config["mode"],
            enable_summary=config.get("enable_summary", False),
            gemini_key=config.get("gemini_key", "")
        )
        
        # Kết nối các tín hiệu an toàn giữa Thread xử lý và giao diện UI
        self.pipeline.subtitle_updated.connect(self.subtitle_win.update_text)
        self.pipeline.error_occurred.connect(self.settings_win.show_error)
        self.pipeline.status_changed.connect(self.settings_win.update_status)
        
        # Chạy luồng nền (Bắt đầu thu âm và gửi API)
        self.pipeline.start()
        
        # Mở hiển thị cửa sổ phụ đề trong suốt
        self.subtitle_win.show()

    def stop_pipeline(self):
        """Dừng công cụ dịch khi user bấm Stop hoặc khi có lỗi"""
        if self.pipeline:
            self.pipeline.stop()
            self.pipeline = None
            
        # Ẩn cửa sổ phụ đề đi
        self.subtitle_win.hide()
        self.settings_win.update_status("Sẵn sàng")

    def run(self):
        """Chạy Event Loop của PyQt"""
        self.settings_win.show() # Chỉ hiện cửa sổ cài đặt lúc ban đầu
        sys.exit(self.app.exec())

if __name__ == "__main__":
    app = PipoLiveTranslateApp()
    app.run()
