import torch
import time
from PySide6.QtCore import QThread, Signal


class TranscriptionWorker(QThread):
    finished_signal = Signal(str, float)
    error_signal = Signal(str)
    loading_signal = Signal(str)

    def __init__(self, model_path="Qwen/Qwen3-ASR-1.7B"):
        super().__init__()
        self.model_path = model_path
        self.audio_data = None
        self.sample_rate = 16000
        self.asr = None

        # Parameters
        self.language = None
        self.context = ""
        self.high_quality = True

    def load_model(self):
        if self.asr is None:
            self.loading_signal.emit(
                "Importing AI Engine (Transformers/Torch)...")

            from qwen_asr import Qwen3ASRModel

            # Detect whether the Flash Attention 2 wheel is installed and loadable.
            attn_impl = "sdpa"
            try:
                import flash_attn
                attn_impl = "flash_attention_2"
                print("Flash Attention 2 detected.")
            except Exception as e:
                print(
                    f"Flash Attention 2 not available. Using SDPA. Reason: {e}")

            self.loading_signal.emit(
                f"Loading Qwen3 weights to GPU (using {attn_impl})...")

            self.asr = Qwen3ASRModel.from_pretrained(
                self.model_path,
                dtype=torch.bfloat16,
                device_map="cuda:0",
                attn_implementation=attn_impl,
                max_inference_batch_size=1
            )
            self.loading_signal.emit("AI Engine Ready.")

    def set_params(self, audio_data, language, context, high_quality=True):
        self.audio_data = audio_data
        self.language = language
        self.context = context
        self.high_quality = high_quality

    def run(self):
        try:
            self.load_model()

            if self.audio_data is None:
                return

            start_time = time.time()
            beam_size = 5 if self.high_quality else 1

            results = self.asr.transcribe(
                audio=(self.audio_data, self.sample_rate),
                language=self.language,
                context=self.context,
                return_time_stamps=False
            )

            duration = time.time() - start_time
            text = results[0].text if results else ""
            self.finished_signal.emit(text, duration)

        except Exception as e:
            self.error_signal.emit(str(e))
