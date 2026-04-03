# Qwen3-ASR Desktop Transcriber

A native Windows desktop application for high-quality speech-to-text using the **Qwen3-1.7B-ASR** model. Optimized for RTX 30/40/50 series GPUs.

## Features

- **'High Quality':** Uses Beam Search (Size 5) for higher accuracy.
- **Extreme Speed:** Tries to use Flash Attention 2 when available and otherwise falls back to SDPA.
- **Multilingual:** Localized language picker with flag/locale labels. Can easily be extended if your language is missing by editing the `languages` entries in `config.json`.
- **Context Hints:** Provide keywords to bias the model towards technical or specific terminology.
- **Dataset Collection (untested):** Save audio/transcript pairs with one click to build a personal fine-tuning dataset. Unsure if these should include time-stamps --> TO-DO.
- **Device Memory:** Remembers your last used microphone.
- **Playback Controls:** Replay the last recording, pause it, stop it, and continue from roughly where you stopped with a small rewind for smoother playback.

## Setup

1. **Prerequisites:**
   - [uv](https://github.com/astral-sh/uv) installed.
   - NVIDIA GPU with CUDA 13.0+ drivers. (Ideally at least 8GB VRAM. Can work on less with proper Flash-Attention configuration)

2. **Installation:**
   From the project root (`qwen/`):

   ```powershell
   uv sync
   ```

3. **Icon (Optional):**
   Place a `.png` or `.ico` file in `assets/` as `icon.png` and/or `icon.ico` to give the application a custom window icon.

## Running the App

If you want a desktop shortcut first, run:

```powershell
powershell -ExecutionPolicy Bypass -File .\setup_shortcut.ps1
```

That creates a `Qwen3-ASR.lnk` shortcut on your desktop pointing at `run.bat`.

The normal launcher is still:

- Double-click **`run.bat`** in the project folder.

Alternatively, via terminal:

```powershell
python src/main.py
```

Or, if you prefer using `uv`:

```powershell
uv run python src/main.py
```

## Usage Tips

- **AI Loading:** On the first launch, the app will download the model weights. Subsequent launches are near-instant.
- **Status Bar:** Contains **Words Per Second (WPS)** and processing duration.
- **Safe Mode:** If Flash Attention 2 is not available, or its wheel does not load correctly, the app automatically falls back to **SDPA**, which is still performant on NVIDIA cards.
- **Languages:** The language picker is loaded from `config.json`, so adding/removing entries there updates the GUI without touching the code.

## Project Structure

- `src/main.py`: Tiny launcher/entrypoint.
- `src/app_window.py`: Main GUI and application flow.
- `src/playback.py`: Playback controller and stream state.
- `src/inference.py`: Background worker for AI transcription.
- `src/utils/config.py`: Config loading/saving helpers.
- `src/utils/constants.py`: GUI text and application constants.
- `config.json`: User config, including remembered device name and language entries.
- `dataset/`: Where saved audio/transcript pairs are stored.
- `assets/`: Place your custom icon files here.
- `run.bat`: Simple launcher for the app.
- `setup_shortcut.ps1`: Creates a desktop shortcut to `run.bat`.
- `pyproject.toml`: Managed environment configuration.

## Further Languages

These are languages which can be added to the list of choices:

Hindi, Arabic, Portuguese, Indonesian, Vietnamese, Turkish, Filipino, Cantonese, Korean, Persian, Thai, Italian, Malay, Polish, Dutch, Romanian, Greek, Hungarian, Czech, Swedish, Danish, Finnish, Macedonian

Edit config.json to add them/remove ones not needed in the pre-configured configuration
