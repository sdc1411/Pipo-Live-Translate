import logging
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
import torch

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Bảng quy đổi từ mã ngôn ngữ UI sang mã chuẩn của NLLB
SOURCE_LANG_MAP = {
    "en-US": "eng_Latn",
    "zh-CN": "zho_Hans",
    "ko-KR": "kor_Hang",
    "ja-JP": "jpn_Jpan"
}

class LocalTranslator:
    """
    Sử dụng mô hình Local Đa ngôn ngữ (NLLB-200) của Meta.
    Hỗ trợ 200 ngôn ngữ, bao gồm Tiếng Việt, Trung, Hàn, Nhật, Thái.
    """
    def __init__(self, model_name="facebook/nllb-200-distilled-600M"):
        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Đang tải siêu mô hình Đa ngôn ngữ {model_name} (1.2GB) lên {self.device.upper()}...")
        
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForSeq2SeqLM.from_pretrained(self.model_name).to(self.device)
            logger.info("Tải mô hình NLLB thành công! Sẵn sàng dịch thuật đa ngôn ngữ.")
        except Exception as e:
            logger.error(f"Lỗi khi tải mô hình NLLB: {e}")
            self.model = None

    def translate(self, text: str, target_lang: str, source_lang_ui: str = "en-US") -> str:
        """
        Dịch đoạn văn bản từ ngôn ngữ Nguồn (Deepgram) sang ngôn ngữ Đích (NLLB).
        """
        if not text.strip() or self.model is None:
            return ""

        # Quy đổi ngôn ngữ
        src_nllb = SOURCE_LANG_MAP.get(source_lang_ui, "eng_Latn")
        
        # Nếu ngôn ngữ nguồn và đích giống nhau, không cần tốn tài nguyên dịch
        if src_nllb == target_lang:
            return text

        try:
            # Thiết lập ngôn ngữ đầu vào cho NLLB
            self.tokenizer.src_lang = src_nllb
            inputs = self.tokenizer(text, return_tensors="pt", padding=True, truncation=True).to(self.device)
            
            # Lấy mã định danh (Token ID) của ngôn ngữ đích để ép NLLB dịch ra ngôn ngữ đó
            forced_bos_token_id = self.tokenizer.convert_tokens_to_ids(target_lang)

            # Sinh văn bản dịch (Inference)
            with torch.no_grad():
                translated_tokens = self.model.generate(
                    **inputs,
                    forced_bos_token_id=forced_bos_token_id,
                    repetition_penalty=1.5, # Phạt lặp từ
                    no_repeat_ngram_size=3  # Không lặp cụm 3 từ
                )
            
            # Giải mã thành chữ
            translated_text = self.tokenizer.decode(translated_tokens[0], skip_special_tokens=True)
            return translated_text
            
        except Exception as e:
            logger.error(f"Lỗi khi dịch bằng NLLB: {e}")
            return "..."
