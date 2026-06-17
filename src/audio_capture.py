import pyaudiowpatch as pyaudio
import numpy as np
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AudioCapture:
    """
    Module thu âm thanh hệ thống sử dụng pyaudiowpatch (WASAPI Loopback).
    Hỗ trợ thu âm thanh từ loa mặc định hoặc tai nghe.
    """
    def __init__(self, chunk_size=4096):
        self.p = pyaudio.PyAudio()
        self.chunk_size = chunk_size
        self.stream = None
        self.device_info = None
        self.is_running = False

    def get_default_loopback_device(self):
        """Tìm thiết bị loopback mặc định (Thường là tai nghe hoặc loa đang sử dụng)"""
        try:
            wasapi_info = self.p.get_host_api_info_by_type(pyaudio.paWASAPI)
        except OSError:
            logger.error("WASAPI is not available on the system.")
            raise Exception("Hệ thống không hỗ trợ WASAPI. Không thể thu âm thanh loopback.")
            
        default_speakers = self.p.get_device_info_by_index(wasapi_info["defaultOutputDevice"])
        
        if not default_speakers["isLoopbackDevice"]:
            for loopback in self.p.get_loopback_device_info_generator():
                if default_speakers["name"] in loopback["name"]:
                    return loopback
                    
            logger.error("Default loopback output device not found.")
            raise Exception("Không tìm thấy thiết bị Loopback mặc định.")
            
        return default_speakers

    def get_all_loopback_devices(self):
        """Lấy danh sách tất cả các thiết bị loopback để hiển thị lên UI (nếu người dùng muốn đổi)"""
        devices = []
        for loopback in self.p.get_loopback_device_info_generator():
            devices.append(loopback)
        return devices

    def start_capture(self, callback, device_index=None):
        """
        Bắt đầu thu âm. 
        callback: Hàm sẽ được gọi mỗi khi có dữ liệu audio mới (PCM 16-bit).
        device_index: ID của thiết bị cần thu (nếu None sẽ lấy mặc định).
        """
        if self.is_running:
            return

        if device_index is not None:
            self.device_info = self.p.get_device_info_by_index(device_index)
        else:
            self.device_info = self.get_default_loopback_device()
            
        logger.info(f"Đang thu âm thanh từ thiết bị: {self.device_info['name']}")
        
        self.stream = self.p.open(
            format=pyaudio.paInt16,
            channels=self.device_info["maxInputChannels"],
            rate=int(self.device_info["defaultSampleRate"]),
            input=True,
            frames_per_buffer=self.chunk_size,
            input_device_index=self.device_info["index"],
            stream_callback=self._get_callback(callback)
        )
        self.stream.start_stream()
        self.is_running = True

    def _get_callback(self, user_callback):
        def callback(in_data, frame_count, time_info, status):
            if in_data and self.is_running:
                # Gọi hàm callback do người dùng truyền vào (gửi raw PCM bytes)
                user_callback(in_data, self.device_info["maxInputChannels"], int(self.device_info["defaultSampleRate"]))
            return (in_data, pyaudio.paContinue)
        return callback

    def stop_capture(self):
        """Dừng thu âm"""
        self.is_running = False
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None
        logger.info("Đã dừng thu âm.")

    def __del__(self):
        if hasattr(self, 'p'):
            self.p.terminate()

if __name__ == "__main__":
    import time
    
    def on_audio(data, channels, rate):
        print(f"Nhận được chunk audio: {len(data)} bytes | Channels: {channels} | Rate: {rate}")
        
    capture = AudioCapture()
    print("Bắt đầu thu âm... (Bật một video trên Youtube để test)")
    capture.start_capture(on_audio)
    
    try:
        time.sleep(5) # Thử thu âm trong 5 giây
    except KeyboardInterrupt:
        pass
    finally:
        capture.stop_capture()
