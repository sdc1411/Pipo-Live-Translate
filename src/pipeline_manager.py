import asyncio
import time
import numpy as np
from PyQt6.QtCore import QThread, pyqtSignal
from src.audio_capture import AudioCapture
from src.stt_client import DeepgramSTTClient
from src.translator import LocalTranslator
from src.logger_summarizer import SessionLogger
import logging
import threading

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PipelineManager(QThread):
    """
    Quản lý luồng dữ liệu (Orchestration):
    Audio -> Deepgram STT -> Gemini Translation -> Tín hiệu PyQt (Signals)
    """
    # Signals để giao tiếp với UI (cập nhật giao diện an toàn từ thread nền)
    subtitle_updated = pyqtSignal(str, str) # (original_text, translated_text)
    error_occurred = pyqtSignal(str)
    status_changed = pyqtSignal(str)

    def __init__(self, deepgram_key: str, source_lang: str = "en-US", target_lang: str = "vie_Latn", translation_mode: str = "chunking", enable_summary: bool = False, gemini_key: str = ""):
        super().__init__()
        self.deepgram_key = deepgram_key
        self.source_lang = source_lang
        self.target_lang = target_lang
        self.translation_mode = translation_mode # 'streaming' hoặc 'chunking'
        
        self.session_logger = SessionLogger(enable_summary, gemini_key)
        
        self.is_running = False
        self.audio_capture = AudioCapture()
        self.stt_client = DeepgramSTTClient(api_key=self.deepgram_key)
        self.translator = LocalTranslator()
        
        # Cấu hình VAD (Voice Activity Detection) / Silence skipping
        self.silence_threshold = 10 # Cấu hình VAD: Hạ mức im lặng xuống cực thấp vì digital loopback có RMS rất nhỏ khi âm lượng yếu
        self.silence_chunks = 0
        self.MAX_SILENCE_CHUNKS = 5 # Số chunk im lặng liên tiếp để ngắt gửi (khoảng 0.5 giây)
        
        # Debounce để tránh gọi Gemini liên tục trong chế độ streaming (Rate Limit protection)
        self.last_translation_time = 0
        self.STREAMING_TRANSLATE_DELAY = 1.5 # Phải chờ 1.5s mới dịch câu mới ở chế độ Streaming
        
        # Biến lưu trữ bản dịch cuối cùng để không bị chớp nhoáng
        self.last_translated_text = "Sẵn sàng dịch thuật trực tiếp..."

    def _calculate_rms(self, audio_data: bytes) -> float:
        """Tính RMS (Root Mean Square) để đo âm lượng của chunk (VAD)"""
        if not audio_data:
            return 0.0
        data_np = np.frombuffer(audio_data, dtype=np.int16)
        rms = np.sqrt(np.mean(np.square(data_np.astype(np.float32))))
        return rms

    def on_audio_data(self, data, channels, rate):
        """Callback nhận audio từ thiết bị Loopback"""
        if not self.is_running:
            return
            
        # VAD: Tính toán âm lượng
        rms = self._calculate_rms(data)
        if rms < self.silence_threshold:
            self.silence_chunks += 1
            # Nếu im lặng liên tục quá ngưỡng cho phép -> Bỏ qua không gửi lên STT
            if self.silence_chunks > self.MAX_SILENCE_CHUNKS:
                return
        else:
            self.silence_chunks = 0 # Có tiếng động trở lại -> Reset
            
        # Gửi audio lên Deepgram thông qua Event Loop của QThread
        if hasattr(self, 'loop') and self.loop.is_running():
            asyncio.run_coroutine_threadsafe(self.stt_client.send_audio(data), self.loop)

    def on_transcript(self, transcript: str, is_final: bool):
        """Callback nhận transcript từ Deepgram"""
        if not transcript.strip():
            return
            
        if self.translation_mode == "chunking":
            # Chế độ theo câu: Chỉ gọi API Dịch khi Deepgram xác nhận đã dứt câu (is_final=True)
            if is_final:
                translated = self.translator.translate(transcript, self.target_lang, self.source_lang)
                if translated and translated != "...":
                    self.last_translated_text = translated
                    self.session_logger.append_line(transcript, translated)
                self.subtitle_updated.emit(transcript, self.last_translated_text)
            else:
                # Đang nói dở câu mới -> Kéo dài thời gian hiển thị bản dịch CŨ để người dùng đọc kịp.
                # Thêm icon đồng hồ cát nhỏ để báo hiệu hệ thống đang nghe câu tiếp theo.
                self.subtitle_updated.emit(transcript, self.last_translated_text + " ⏳") 
        else:
            # Chế độ Streaming (Liên tục): Dịch ngay cả khi chưa dứt câu.
            current_time = time.time()
            if is_final or (current_time - self.last_translation_time >= self.STREAMING_TRANSLATE_DELAY):
                translated = self.translator.translate(transcript, self.target_lang, self.source_lang)
                if translated and translated != "...":
                    self.last_translated_text = translated
                    if is_final:
                        self.session_logger.append_line(transcript, translated)
                self.subtitle_updated.emit(transcript, self.last_translated_text)
                self.last_translation_time = current_time

    async def _async_run(self):
        """Chạy các tác vụ bất đồng bộ (WebSocket STT)"""
        self.stt_client.set_callback(self.on_transcript)
        
        try:
            self.audio_device = self.audio_capture.get_default_loopback_device()
            rate = int(self.audio_device["defaultSampleRate"])
            channels = self.audio_device["maxInputChannels"]
        except Exception as e:
            self.error_occurred.emit(f"Lỗi khởi tạo Audio: {e}")
            return

        self.status_changed.emit("Đang kết nối Deepgram...")
        connected = await self.stt_client.connect(sample_rate=rate, channels=channels, language=self.source_lang)
        
        if not connected:
            self.error_occurred.emit("Không thể kết nối Deepgram. Kiểm tra lại API Key hoặc Mạng.")
            return

        self.status_changed.emit("Đang hoạt động (Lắng nghe...)")
        self.audio_capture.start_capture(self.on_audio_data)

        # Giữ thread hoạt động để hứng sự kiện
        while self.is_running:
            await asyncio.sleep(0.1)

        # Dọn dẹp tài nguyên khi dừng
        self.audio_capture.stop_capture()
        await self.stt_client.disconnect()
        self.status_changed.emit("Đã dừng.")

    def run(self):
        """Hàm chính của QThread"""
        self.is_running = True
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(self._async_run())
        self.loop.close()

    def stop(self):
        """Dừng thu âm và nhận diện"""
        self.is_running = False
        self.stt_client.disconnect()
        self.audio_capture.stop_capture()
        
        if self.session_logger.enable_summary:
            self.status_changed.emit("Đang gửi file log cho Gemini tóm tắt...")
            def _summarize():
                res = self.session_logger.generate_summary()
                self.status_changed.emit(f"Tóm tắt: {res}")
            threading.Thread(target=_summarize, daemon=True).start()
        self.wait()
