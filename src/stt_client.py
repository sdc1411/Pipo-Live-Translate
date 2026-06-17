import asyncio
import websockets
import json
import logging
from typing import Callable, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DeepgramSTTClient:
    """
    Client kết nối với Deepgram Streaming API qua WebSocket.
    Nhận audio chunk và trả về text (streaming/interim và final results).
    """
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.ws = None
        self.is_running = False
        self.on_transcript_callback: Optional[Callable[[str, bool], None]] = None

    def set_callback(self, callback: Callable[[str, bool], None]):
        """
        Gắn hàm callback để xử lý text trả về.
        Hàm callback nhận 2 tham số:
        - transcript (str): Nội dung nhận diện được.
        - is_final (bool): Đánh dấu đây là kết quả cuối cùng của câu chưa (hay mới chỉ là tạm thời - interim).
        """
        self.on_transcript_callback = callback

    async def connect(self, sample_rate: int, channels: int, language: str = "en-US"):
        # Cấu hình query parameters cho API (Yêu cầu interim_results để có độ trễ thấp nhất)
        url = (f"wss://api.deepgram.com/v1/listen?"
               f"model=nova-2&encoding=linear16&sample_rate={sample_rate}&channels={channels}"
               f"&language={language}&interim_results=true&endpointing=800")
        
        headers = {
            "Authorization": f"Token {self.api_key}"
        }
        
        try:
            self.ws = await websockets.connect(url, additional_headers=headers)
            self.is_running = True
            logger.info(f"Đã kết nối thành công tới Deepgram STT (Ngôn ngữ: {language}).")
            
            # Khởi chạy background loop để liên tục lắng nghe phản hồi từ Deepgram
            asyncio.create_task(self._receive_loop())
            return True
        except Exception as e:
            logger.error(f"Lỗi khi kết nối tới Deepgram: {e}")
            return False

    async def _receive_loop(self):
        try:
            while self.is_running and self.ws:
                msg = await self.ws.recv()
                data = json.loads(msg)
                
                # Phân tích cú pháp JSON phản hồi từ Deepgram
                if data.get("type") == "Results":
                    channel = data.get("channel", {})
                    alternatives = channel.get("alternatives", [])
                    if alternatives:
                        transcript = alternatives[0].get("transcript", "")
                        is_final = data.get("is_final", False)
                        
                        if transcript and self.on_transcript_callback:
                            self.on_transcript_callback(transcript, is_final)
                elif data.get("type") == "Error":
                    logger.error(f"Deepgram trả về lỗi: {data.get('message')} - {data.get('description')}")
                            
        except websockets.exceptions.ConnectionClosed as e:
            logger.info(f"Kết nối WebSocket tới Deepgram đã đóng. Mã: {e.code}, Lý do: {e.reason}")
        except Exception as e:
            logger.error(f"Lỗi trong _receive_loop Deepgram: {e}")
        finally:
            self.is_running = False

    async def send_audio(self, audio_data: bytes):
        """Gửi raw PCM audio bytes lên Deepgram"""
        if self.is_running and self.ws:
            try:
                await self.ws.send(audio_data)
            except websockets.exceptions.ConnectionClosed:
                logger.warning("Không thể gửi Audio: WebSocket đã đóng.")
                self.is_running = False
            except Exception as e:
                logger.error(f"Lỗi khi gửi audio lên Deepgram: {e}")

    async def disconnect(self):
        """Ngắt kết nối an toàn"""
        self.is_running = False
        if self.ws:
            try:
                # Gửi tín hiệu đóng luồng chuẩn cho Deepgram
                await self.ws.send(json.dumps({"type": "CloseStream"}))
                await self.ws.close()
            except Exception:
                pass
            finally:
                self.ws = None
                logger.info("Đã ngắt kết nối Deepgram.")
