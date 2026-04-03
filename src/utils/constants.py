APP_ID = "qwen3.asr.transcriber.v2"
APP_TITLE = "Qwen3-ASR Transcriber"

WINDOW_WIDTH = 750
WINDOW_HEIGHT = 700
SAMPLE_RATE = 16000
PLAYBACK_CONTINUE_REWIND_SECONDS = 1

CONFIG_FILE_NAME = "config.json"
EXPORT_DIR_NAME = "dataset"
ASSETS_DIR_NAME = "assets"
ICON_FILE_NAMES = ("icon.ico", "icon.png")

CONFIG_KEY_LAST_DEVICE_NAME = "last_device_name"
CONFIG_KEY_LANGUAGES = "languages"
CONFIG_KEY_LABEL = "label"
CONFIG_KEY_VALUE = "value"
CONFIG_KEY_ATTENTION_BACKEND_CACHE = "attention_backend_cache"
CONFIG_KEY_BACKEND = "backend"
CONFIG_KEY_REASON = "reason"
CONFIG_KEY_RUNTIME_FINGERPRINT = "runtime_fingerprint"
CONFIG_KEY_PYTHON_VERSION = "python_version"
CONFIG_KEY_TORCH_VERSION = "torch_version"
CONFIG_KEY_CUDA_VERSION = "cuda_version"
CONFIG_KEY_FLASH_ATTN_VERSION = "flash_attn_version"

ATTENTION_BACKEND_SDPA = "sdpa"
ATTENTION_BACKEND_FLASH_2 = "flash_attention_2"

DEFAULT_LANGUAGE_OPTIONS = [
    {CONFIG_KEY_LABEL: "🌐 Auto Detect", CONFIG_KEY_VALUE: None},
    {CONFIG_KEY_LABEL: "🇺🇸 English", CONFIG_KEY_VALUE: "English"},
    {CONFIG_KEY_LABEL: "🇩🇪 Deutsch", CONFIG_KEY_VALUE: "German"},
    {CONFIG_KEY_LABEL: "🇨🇳 中文", CONFIG_KEY_VALUE: "Chinese"},
    {CONFIG_KEY_LABEL: "🇷🇺 Русский", CONFIG_KEY_VALUE: "Russian"},
    {CONFIG_KEY_LABEL: "🇯🇵 日本語", CONFIG_KEY_VALUE: "Japanese"},
    {CONFIG_KEY_LABEL: "🇪🇸 Español", CONFIG_KEY_VALUE: "Spanish"},
    {CONFIG_KEY_LABEL: "🇫🇷 Français", CONFIG_KEY_VALUE: "French"},
]

CONFIG_DEFAULTS = {
    CONFIG_KEY_LAST_DEVICE_NAME: None,
    CONFIG_KEY_LANGUAGES: DEFAULT_LANGUAGE_OPTIONS,
    CONFIG_KEY_ATTENTION_BACKEND_CACHE: None,
}

STATUS_TEMPLATE = "Status: {}"
STATUS_READY = "Ready"
STATUS_COPIED_TO_CLIPBOARD = "Copied to clipboard!"
STATUS_PLAYING_BACK = "Playing back..."
STATUS_PLAYBACK_PAUSED = "Playback paused"
STATUS_PLAYBACK_STOPPED = "Playback stopped"
STATUS_PLAYBACK_FINISHED = "Playback finished"
STATUS_RECORDING = "Recording..."
STATUS_PROCESSING = "Processing via Qwen3-ASR..."
STATUS_ERROR = "Error"
STATUS_ERROR_NO_MICROPHONE_SELECTED = "Error - No microphone selected"
STATUS_ENGINE_LOADING = "Loading AI Engine..."

STATUS_DONE_TEMPLATE = "Done ({:.2f}s | {:.2f} words/sec)"
STATUS_SAVED_TEMPLATE = "Saved to {}"
STATUS_PLAYBACK_ERROR_TEMPLATE = "Playback error - {}"
STATUS_DEVICE_LOAD_ERROR_TEMPLATE = "Error loading devices: {}"

LABEL_SELECT_MICROPHONE = "Select Microphone:"
LABEL_SELECT_LANGUAGE = "Select Language:"
LABEL_TRANSCRIPTION_CONTEXT = "Transcription Context (Hints):"

PLACEHOLDER_CONTEXT = "Enter context keywords here (for example: coding, AI, hardware)"
PLACEHOLDER_TRANSCRIPTION = "Transcription will appear here..."

CHECKBOX_HIGH_QUALITY = "High Quality Mode (Beam Search - Slower but more accurate)"

BUTTON_START_RECORDING = "Start Recording"
BUTTON_LOADING_ENGINE = "Loading AI Engine..."
BUTTON_STOP_AND_TRANSCRIBE = "Stop & Transcribe"
BUTTON_TRANSCRIBING = "Transcribing..."
BUTTON_COPY_TRANSCRIPT = "Copy Transcript"
BUTTON_PLAY_LAST_AUDIO = "Play Last Audio"
BUTTON_CONTINUE_PLAYBACK = "Continue Playback"
BUTTON_PAUSE_PLAYBACK = "Pause Playback"
BUTTON_RESUME_PLAYBACK = "Resume Playback"
BUTTON_STOP_PLAYBACK = "Stop Playback"
BUTTON_SAVE_FOR_FINE_TUNING = "Save for Fine-Tuning"

MICROPHONE_DEFAULT_SUFFIX = " (Default)"
ERROR_TEXT_TEMPLATE = "ERROR: {}"
ERROR_NO_AUDIO_RECORDED = "No audio recorded."
ERROR_COULD_NOT_START_AUDIO_STREAM_TEMPLATE = "Could not start audio stream: {}"

RECORD_BUTTON_STYLE_DEFAULT = "font-size: 16px; font-weight: bold;"
RECORD_BUTTON_STYLE_RECORDING = "font-size: 16px; font-weight: bold; color: red;"
RECORD_BUTTON_STYLE_BUSY = "font-size: 16px; font-weight: bold; color: gray;"
