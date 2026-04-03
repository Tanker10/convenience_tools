import ctypes
import math
import os

import numpy as np
import sounddevice as sd
import soundfile as sf
from scipy.signal import resample_poly
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from inference import TranscriptionWorker
from playback import PlaybackController
from utils.config import load_config, save_config
from utils.constants import (
    APP_ID,
    APP_TITLE,
    ASSETS_DIR_NAME,
    BUTTON_LOADING_ENGINE,
    BUTTON_CONTINUE_PLAYBACK,
    BUTTON_COPY_TRANSCRIPT,
    BUTTON_PAUSE_PLAYBACK,
    BUTTON_PLAY_LAST_AUDIO,
    BUTTON_RESUME_PLAYBACK,
    BUTTON_SAVE_FOR_FINE_TUNING,
    BUTTON_START_RECORDING,
    BUTTON_STOP_AND_TRANSCRIBE,
    BUTTON_STOP_PLAYBACK,
    BUTTON_TRANSCRIBING,
    CHECKBOX_HIGH_QUALITY,
    CONFIG_FILE_NAME,
    CONFIG_KEY_LANGUAGES,
    CONFIG_KEY_LAST_DEVICE_NAME,
    ERROR_COULD_NOT_START_AUDIO_STREAM_TEMPLATE,
    ERROR_NO_AUDIO_RECORDED,
    ERROR_TEXT_TEMPLATE,
    EXPORT_DIR_NAME,
    ICON_FILE_NAMES,
    LABEL_SELECT_LANGUAGE,
    LABEL_SELECT_MICROPHONE,
    LABEL_TRANSCRIPTION_CONTEXT,
    MICROPHONE_DEFAULT_SUFFIX,
    PLACEHOLDER_CONTEXT,
    PLACEHOLDER_TRANSCRIPTION,
    PLAYBACK_CONTINUE_REWIND_SECONDS,
    RECORD_BUTTON_STYLE_BUSY,
    RECORD_BUTTON_STYLE_DEFAULT,
    RECORD_BUTTON_STYLE_RECORDING,
    SAMPLE_RATE,
    STATUS_COPIED_TO_CLIPBOARD,
    STATUS_DEVICE_LOAD_ERROR_TEMPLATE,
    STATUS_DONE_TEMPLATE,
    STATUS_ERROR,
    STATUS_ERROR_NO_MICROPHONE_SELECTED,
    STATUS_ENGINE_LOADING,
    STATUS_PLAYBACK_ERROR_TEMPLATE,
    STATUS_PLAYBACK_FINISHED,
    STATUS_PLAYBACK_PAUSED,
    STATUS_PLAYBACK_STOPPED,
    STATUS_PLAYING_BACK,
    STATUS_PROCESSING,
    STATUS_READY,
    STATUS_RECORDING,
    STATUS_SAVED_TEMPLATE,
    STATUS_TEMPLATE,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)

try:
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
except Exception:
    pass


class ASRApp(QMainWindow):
    playback_finished_signal = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)

        self.app_dir = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__)))
        self.config_file = os.path.join(self.app_dir, CONFIG_FILE_NAME)
        self.export_dir = os.path.join(self.app_dir, EXPORT_DIR_NAME)
        self.assets_dir = os.path.join(self.app_dir, ASSETS_DIR_NAME)
        self.sample_rate = SAMPLE_RATE
        self.input_sample_rate = SAMPLE_RATE
        self.stream = None
        self.is_recording = False
        self.audio_frames = []
        self.model_ready = False

        self.ensure_directories()
        self.config = load_config(self.config_file)
        self.playback = PlaybackController(
            sample_rate=self.sample_rate,
            rewind_seconds=PLAYBACK_CONTINUE_REWIND_SECONDS,
            emit_finished_signal=self.playback_finished_signal.emit,
        )
        self.worker = TranscriptionWorker(config_file=self.config_file)

        self.worker.finished_signal.connect(self.on_transcription_finished)
        self.worker.error_signal.connect(self.on_error)
        self.worker.loading_signal.connect(self.on_loading_status)
        self.worker.ready_signal.connect(self.on_model_ready)
        self.playback_finished_signal.connect(self.on_playback_finished)

        self.init_ui()
        self.apply_config()
        self.apply_icon()
        QTimer.singleShot(100, self.worker.start)

    def ensure_directories(self):
        os.makedirs(self.export_dir, exist_ok=True)
        os.makedirs(self.assets_dir, exist_ok=True)

    def set_status(self, message):
        self.status_label.setText(STATUS_TEMPLATE.format(message))

    def set_record_button(self, text, style, enabled=True):
        self.record_btn.setText(text)
        self.record_btn.setStyleSheet(style)
        self.record_btn.setEnabled(enabled)

    def close_input_stream(self):
        if self.stream is None:
            return
        if self.stream.active:
            self.stream.stop()
        self.stream.close()
        self.stream = None

    def apply_icon(self):
        for icon_name in ICON_FILE_NAMES:
            path = os.path.join(self.assets_dir, icon_name)
            if os.path.exists(path):
                self.setWindowIcon(QIcon(path))
                break

    def apply_config(self):
        last_name = self.config.get(CONFIG_KEY_LAST_DEVICE_NAME)
        if not last_name:
            return

        index = self.device_combo.findText(last_name, Qt.MatchContains)
        if index >= 0:
            self.device_combo.setCurrentIndex(index)

    def populate_input_devices(self):
        try:
            devices = sd.query_devices()
            hostapis = sd.query_hostapis()
            default_input = sd.default.device[0]
            input_devices = [
                (i, device, hostapis[device["hostapi"]]["name"])
                for i, device in enumerate(devices)
                if device["max_input_channels"] > 0
            ]

            preferred_hostapis = (
                "Windows WASAPI",
                "Windows DirectSound",
                "MME",
                "Windows WDM-KS",
            )

            selected_devices = []
            for hostapi_name in preferred_hostapis:
                matching_devices = [
                    (i, device)
                    for i, device, api_name in input_devices
                    if api_name == hostapi_name
                ]
                if matching_devices:
                    selected_devices = matching_devices
                    break

            if not selected_devices:
                selected_devices = [(i, device) for i, device, _ in input_devices]

            for i, device in selected_devices:
                name = device["name"]
                if i == default_input:
                    name += MICROPHONE_DEFAULT_SUFFIX
                self.device_combo.addItem(name, i)
        except Exception as e:
            self.device_combo.addItem(
                STATUS_DEVICE_LOAD_ERROR_TEMPLATE.format(e))

    def populate_languages(self):
        self.lang_combo.clear()
        for entry in self.config.get(CONFIG_KEY_LANGUAGES, []):
            self.lang_combo.addItem(entry["label"], entry.get("value"))

    def selected_input_sample_rate(self):
        device_idx = self.device_combo.currentData()
        if device_idx is None:
            return self.sample_rate

        device_info = sd.query_devices(device_idx)
        default_sample_rate = device_info.get(
            "default_samplerate", self.sample_rate)
        return int(round(default_sample_rate)) or self.sample_rate

    def normalize_recorded_audio(self):
        audio_data = np.concatenate(
            self.audio_frames, axis=0).flatten().astype(np.float32, copy=False)

        if self.input_sample_rate == self.sample_rate:
            return audio_data

        common_divisor = math.gcd(self.sample_rate, self.input_sample_rate)
        return resample_poly(
            audio_data,
            self.sample_rate // common_divisor,
            self.input_sample_rate // common_divisor,
        ).astype(np.float32, copy=False)

    def init_ui(self):
        central_widget = QWidget()
        layout = QVBoxLayout()

        self.device_combo = QComboBox()
        self.populate_input_devices()
        layout.addWidget(QLabel(LABEL_SELECT_MICROPHONE))
        layout.addWidget(self.device_combo)

        self.lang_combo = QComboBox()
        self.populate_languages()
        layout.addWidget(QLabel(LABEL_SELECT_LANGUAGE))
        layout.addWidget(self.lang_combo)

        self.context_input = QLineEdit()
        self.context_input.setPlaceholderText(PLACEHOLDER_CONTEXT)
        layout.addWidget(QLabel(LABEL_TRANSCRIPTION_CONTEXT))
        layout.addWidget(self.context_input)

        self.quality_checkbox = QCheckBox(CHECKBOX_HIGH_QUALITY)
        self.quality_checkbox.setChecked(True)
        layout.addWidget(self.quality_checkbox)

        self.record_btn = QPushButton(BUTTON_START_RECORDING)
        self.record_btn.setMinimumHeight(60)
        self.record_btn.setStyleSheet(RECORD_BUTTON_STYLE_DEFAULT)
        self.record_btn.clicked.connect(self.toggle_recording)
        layout.addWidget(self.record_btn)

        self.status_label = QLabel()
        self.set_status(STATUS_READY)
        layout.addWidget(self.status_label)

        self.text_area = QTextEdit()
        self.text_area.setPlaceholderText(PLACEHOLDER_TRANSCRIPTION)
        layout.addWidget(self.text_area)

        self.copy_btn = QPushButton(BUTTON_COPY_TRANSCRIPT)
        self.copy_btn.setEnabled(False)
        self.copy_btn.clicked.connect(self.copy_to_clipboard)
        layout.addWidget(self.copy_btn)

        actions_layout = QHBoxLayout()

        self.play_btn = QPushButton(BUTTON_PLAY_LAST_AUDIO)
        self.play_btn.setEnabled(False)
        self.play_btn.clicked.connect(self.play_last_audio)
        actions_layout.addWidget(self.play_btn)

        self.stop_playback_btn = QPushButton(BUTTON_STOP_PLAYBACK)
        self.stop_playback_btn.setEnabled(False)
        self.stop_playback_btn.clicked.connect(
            self.stop_audio_playback_for_continue)
        actions_layout.addWidget(self.stop_playback_btn)

        self.save_btn = QPushButton(BUTTON_SAVE_FOR_FINE_TUNING)
        self.save_btn.setEnabled(False)
        self.save_btn.clicked.connect(self.save_sample)
        actions_layout.addWidget(self.save_btn)

        layout.addLayout(actions_layout)
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)
        self.set_record_button(BUTTON_LOADING_ENGINE,
                               RECORD_BUTTON_STYLE_BUSY, enabled=False)
        self.set_status(STATUS_ENGINE_LOADING)
        self.update_playback_controls()

    def update_playback_controls(self):
        self.play_btn.setEnabled(self.playback.has_audio())
        self.stop_playback_btn.setEnabled(
            self.playback.is_playing or self.playback.is_paused)
        self.play_btn.setText(
            self.playback.play_button_text(
                BUTTON_PLAY_LAST_AUDIO,
                BUTTON_CONTINUE_PLAYBACK,
                BUTTON_PAUSE_PLAYBACK,
                BUTTON_RESUME_PLAYBACK,
            )
        )

    def reset_recording_output(self):
        self.audio_frames = []
        self.playback.clear_audio()
        self.save_btn.setEnabled(False)
        self.copy_btn.setEnabled(False)
        self.update_playback_controls()

    def copy_to_clipboard(self):
        text = self.text_area.toPlainText()
        if text:
            QApplication.clipboard().setText(text)
            self.set_status(STATUS_COPIED_TO_CLIPBOARD)

    def audio_callback(self, indata, frames, time_info, status):
        if status:
            print(f"Audio status: {status}")
        self.audio_frames.append(indata.copy())

    def toggle_recording(self):
        if self.is_recording:
            self.stop_recording()
        else:
            self.start_recording()

    def start_recording(self):
        if not self.model_ready:
            self.set_status(STATUS_ENGINE_LOADING)
            return

        self.playback.close()
        self.reset_recording_output()

        device_idx = self.device_combo.currentData()
        if device_idx is None:
            self.set_status(STATUS_ERROR_NO_MICROPHONE_SELECTED)
            return

        self.config[CONFIG_KEY_LAST_DEVICE_NAME] = self.device_combo.currentText()
        save_config(self.config_file, self.config)

        try:
            self.input_sample_rate = self.selected_input_sample_rate()
            self.stream = sd.InputStream(
                samplerate=self.input_sample_rate,
                device=device_idx,
                channels=1,
                dtype="float32",
                callback=self.audio_callback,
            )
            self.stream.start()
        except Exception as e:
            self.on_error(
                ERROR_COULD_NOT_START_AUDIO_STREAM_TEMPLATE.format(e))
            return

        self.is_recording = True
        self.set_record_button(BUTTON_STOP_AND_TRANSCRIBE,
                               RECORD_BUTTON_STYLE_RECORDING)
        self.set_status(STATUS_RECORDING)

    def stop_recording(self):
        self.close_input_stream()
        self.is_recording = False
        self.set_record_button(BUTTON_TRANSCRIBING,
                               RECORD_BUTTON_STYLE_BUSY, enabled=False)
        self.set_status(STATUS_PROCESSING)

        if not self.audio_frames:
            self.on_error(ERROR_NO_AUDIO_RECORDED)
            return

        audio_data = self.normalize_recorded_audio()
        self.playback.set_audio(audio_data)
        self.update_playback_controls()

        self.worker.set_params(
            audio_data=audio_data,
            language=self.lang_combo.currentData(),
            context=self.context_input.text(),
            high_quality=self.quality_checkbox.isChecked(),
        )
        self.worker.start()

    def play_last_audio(self):
        if self.playback.is_playing:
            self.playback.pause()
            self.set_status(STATUS_PLAYBACK_PAUSED)
            self.update_playback_controls()
            return

        self.playback.rewind_for_continue()

        try:
            self.playback.start()
            self.set_status(STATUS_PLAYING_BACK)
        except Exception as e:
            self.playback.reset(position=self.playback.position)
            self.set_status(STATUS_PLAYBACK_ERROR_TEMPLATE.format(e))
        self.update_playback_controls()

    def stop_audio_playback_for_continue(self):
        was_active = self.playback.is_playing or self.playback.is_paused
        self.playback.stop_for_continue()
        if was_active:
            self.set_status(STATUS_PLAYBACK_STOPPED)
        self.update_playback_controls()

    def on_playback_finished(self):
        if self.playback.finish():
            self.set_status(STATUS_PLAYBACK_FINISHED)
            self.update_playback_controls()

    def save_sample(self):
        if not self.playback.has_audio():
            return

        import datetime

        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        wav_path = os.path.join(self.export_dir, f"sample_{timestamp}.wav")
        txt_path = os.path.join(self.export_dir, f"sample_{timestamp}.txt")

        sf.write(wav_path, self.playback.audio_data, self.sample_rate)
        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(self.text_area.toPlainText())

        self.set_status(STATUS_SAVED_TEMPLATE.format(
            os.path.relpath(wav_path, self.app_dir)))

    def on_loading_status(self, message):
        self.set_status(message)

    def on_model_ready(self):
        self.model_ready = True
        if not self.is_recording:
            self.set_record_button(BUTTON_START_RECORDING,
                                   RECORD_BUTTON_STYLE_DEFAULT)
        self.set_status(STATUS_READY)

    def on_transcription_finished(self, text, duration):
        self.text_area.setPlainText(text)
        self.set_record_button(BUTTON_START_RECORDING,
                               RECORD_BUTTON_STYLE_DEFAULT)
        self.save_btn.setEnabled(True)
        self.copy_btn.setEnabled(True)
        self.update_playback_controls()

        words = len(text.split())
        wps = words / duration if duration > 0 else 0
        self.set_status(STATUS_DONE_TEMPLATE.format(duration, wps))

    def on_error(self, error_msg):
        self.text_area.setPlainText(ERROR_TEXT_TEMPLATE.format(error_msg))
        if self.model_ready:
            self.set_record_button(BUTTON_START_RECORDING,
                                   RECORD_BUTTON_STYLE_DEFAULT)
        else:
            self.set_record_button(BUTTON_LOADING_ENGINE,
                                   RECORD_BUTTON_STYLE_BUSY, enabled=False)
        self.set_status(STATUS_ERROR)
        self.update_playback_controls()

    def closeEvent(self, event):
        self.playback.close()
        self.close_input_stream()
        super().closeEvent(event)
