import sounddevice as sd


class PlaybackController:
    def __init__(self, sample_rate, rewind_seconds, emit_finished_signal):
        self.sample_rate = sample_rate
        self.rewind_frames = int(sample_rate * rewind_seconds)
        self.emit_finished_signal = emit_finished_signal

        self.audio_data = None
        self.position = 0
        self.stream = None
        self.is_playing = False
        self.is_paused = False
        self.completion_pending = False
        self.offer_continue = False

    def has_audio(self):
        return self.audio_data is not None and len(self.audio_data) > 0

    def has_unfinished_audio(self):
        return self.has_audio() and 0 < self.position < len(self.audio_data)

    def set_audio(self, audio_data):
        self.audio_data = audio_data
        self.reset()

    def clear_audio(self):
        self.stop()
        self.audio_data = None

    def reset(self, position=0, allow_continue=False):
        self.position = position
        self.is_playing = False
        self.is_paused = False
        self.completion_pending = False
        self.offer_continue = allow_continue and self.has_unfinished_audio()

    def play_button_text(self, play_label, continue_label, pause_label, resume_label):
        if not self.has_audio():
            return play_label
        if self.is_playing:
            return pause_label
        if self.is_paused:
            return resume_label
        if self.offer_continue and self.has_unfinished_audio():
            return continue_label
        return play_label

    def playback_callback(self, outdata, frames, time_info, status):
        if status:
            print(f"Playback status: {status}")

        outdata.fill(0)
        remaining_frames = len(self.audio_data) - self.position
        if remaining_frames <= 0:
            raise sd.CallbackStop()

        chunk_size = min(frames, remaining_frames)
        chunk = self.audio_data[self.position:self.position + chunk_size]
        outdata[:chunk_size, 0] = chunk
        self.position += chunk_size

        if chunk_size < frames:
            raise sd.CallbackStop()

    def start(self):
        if self.position >= len(self.audio_data):
            self.position = 0

        self.stop(reset_position=False)
        self.completion_pending = True
        self.offer_continue = False
        self.stream = sd.OutputStream(
            samplerate=self.sample_rate,
            channels=1,
            dtype="float32",
            callback=self.playback_callback,
            finished_callback=self._finished_callback,
        )
        self.stream.start()
        self.is_playing = True
        self.is_paused = False

    def pause(self):
        self.stop(reset_position=False)
        self.is_paused = True

    def stop(self, reset_position=True):
        self.completion_pending = False
        stream = self.stream
        self.stream = None

        if stream is not None:
            if stream.active:
                stream.stop()
            stream.close()

        self.is_playing = False
        self.is_paused = False

        if reset_position:
            self.position = 0
            self.offer_continue = False

    def stop_for_continue(self):
        self.offer_continue = self.has_unfinished_audio()
        self.stop(reset_position=not self.offer_continue)

    def rewind_for_continue(self):
        if self.offer_continue and self.has_unfinished_audio():
            self.position = max(0, self.position - self.rewind_frames)

    def finish(self):
        self.stream = None
        if not self.completion_pending:
            return False

        self.reset()
        return True

    def close(self):
        self.stop()

    def _finished_callback(self):
        self.emit_finished_signal()
        return None
