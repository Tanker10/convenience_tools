import importlib.metadata
import sys
import torch
import time
from PySide6.QtCore import QThread, Signal

from utils.config import load_config, save_config
from utils.constants import (
    ATTENTION_BACKEND_FLASH_2,
    ATTENTION_BACKEND_SDPA,
    CONFIG_KEY_ATTENTION_BACKEND_CACHE,
    CONFIG_KEY_BACKEND,
    CONFIG_KEY_CUDA_VERSION,
    CONFIG_KEY_FLASH_ATTN_VERSION,
    CONFIG_KEY_PYTHON_VERSION,
    CONFIG_KEY_REASON,
    CONFIG_KEY_RUNTIME_FINGERPRINT,
    CONFIG_KEY_TORCH_VERSION,
)


class TranscriptionWorker(QThread):
    finished_signal = Signal(str, float)
    error_signal = Signal(str)
    loading_signal = Signal(str)
    ready_signal = Signal()

    def __init__(self, model_path="Qwen/Qwen3-ASR-1.7B", config_file=None):
        super().__init__()
        self.model_path = model_path
        self.config_file = config_file
        self.audio_data = None
        self.sample_rate = 16000
        self.asr = None

        # Parameters
        self.language = None
        self.context = ""
        self.high_quality = True

    def runtime_fingerprint(self):
        try:
            flash_attn_version = importlib.metadata.version("flash-attn")
        except importlib.metadata.PackageNotFoundError:
            flash_attn_version = None

        return {
            CONFIG_KEY_PYTHON_VERSION: sys.version.split()[0],
            CONFIG_KEY_TORCH_VERSION: torch.__version__,
            CONFIG_KEY_CUDA_VERSION: torch.version.cuda,
            CONFIG_KEY_FLASH_ATTN_VERSION: flash_attn_version,
        }

    def load_cached_backend(self, runtime_fingerprint):
        if not self.config_file:
            return None

        config = load_config(self.config_file)
        cache = config.get(CONFIG_KEY_ATTENTION_BACKEND_CACHE)
        if not isinstance(cache, dict):
            return None

        if cache.get(CONFIG_KEY_RUNTIME_FINGERPRINT) != runtime_fingerprint:
            return None

        backend = cache.get(CONFIG_KEY_BACKEND)
        if backend in (ATTENTION_BACKEND_SDPA, ATTENTION_BACKEND_FLASH_2):
            print(f"Using cached attention backend: {backend}")
            return backend

        return None

    def save_backend_cache(self, backend, runtime_fingerprint, reason=None):
        if not self.config_file:
            return

        config = load_config(self.config_file)
        cache = {
            CONFIG_KEY_BACKEND: backend,
            CONFIG_KEY_RUNTIME_FINGERPRINT: runtime_fingerprint,
        }
        if reason:
            cache[CONFIG_KEY_REASON] = reason

        config[CONFIG_KEY_ATTENTION_BACKEND_CACHE] = cache
        save_config(self.config_file, config)

    def resolve_attention_backend(self):
        runtime_fingerprint = self.runtime_fingerprint()
        cached_backend = self.load_cached_backend(runtime_fingerprint)
        if cached_backend:
            return cached_backend, runtime_fingerprint

        backend = ATTENTION_BACKEND_SDPA
        failure_reason = None
        try:
            import flash_attn
            backend = ATTENTION_BACKEND_FLASH_2
            print("Flash Attention 2 detected.")
        except Exception as e:
            failure_reason = str(e)
            print(
                f"Flash Attention 2 not available. Using SDPA. Reason: {failure_reason}")

        self.save_backend_cache(backend, runtime_fingerprint, failure_reason)
        return backend, runtime_fingerprint

    def load_model(self):
        if self.asr is None:
            self.loading_signal.emit(
                "Importing AI Engine (Transformers/Torch)...")

            from qwen_asr import Qwen3ASRModel

            attn_impl, runtime_fingerprint = self.resolve_attention_backend()

            self.loading_signal.emit(
                f"Loading Qwen3 weights to GPU (using {attn_impl})...")

            try:
                self.asr = Qwen3ASRModel.from_pretrained(
                    self.model_path,
                    dtype=torch.bfloat16,
                    device_map="cuda:0",
                    attn_implementation=attn_impl,
                    max_inference_batch_size=1
                )
            except Exception as e:
                if attn_impl != ATTENTION_BACKEND_FLASH_2:
                    raise

                print(
                    "Flash Attention 2 load failed during model init. Falling back to SDPA. "
                    f"Reason: {e}"
                )
                attn_impl = ATTENTION_BACKEND_SDPA
                self.save_backend_cache(attn_impl, runtime_fingerprint, str(e))
                self.loading_signal.emit(
                    "Flash Attention 2 init failed. Retrying with SDPA...")
                self.asr = Qwen3ASRModel.from_pretrained(
                    self.model_path,
                    dtype=torch.bfloat16,
                    device_map="cuda:0",
                    attn_implementation=attn_impl,
                    max_inference_batch_size=1
                )

            self.loading_signal.emit("AI Engine Ready.")
            self.ready_signal.emit()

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
