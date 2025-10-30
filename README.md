# Emotional Speech Generation — Prototype

This repository contains:
- DESIGN.md — system design for an emotionally expressive narration TTS.
- solution.py — a simple, runnable TTS prototype.

## Library Choice
- Uses `pyttsx3` (offline, no API keys). It’s lightweight and easy to run on Windows.
- Styles are implemented via rate/volume presets for a basic “neutral vs. enthusiastic/calm/sad” feel.

## Setup
1. Python 3.9+ recommended. (better use latest python)
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage
make some test for yourself at first, basic things
```bash
python solution.py "Hello world" hello.wav
```

Optional style presets:
```bash
python solution.py "This is a calm narration." calm.wav --style calm
python solution.py "Let's make it exciting!" excited.wav --style enthusiastic
python solution.py "A neutral read." neutral.wav --style neutral
python solution.py "A sad read." sad.wav --style sad
```

Supported styles: `neutral`, `enthusiastic` (alias: `excited`), `calm` (aliases: `narration`, `documentary`), `sad`. 
its just slow, normal, and fast.

Output: 16‑bit PCM WAV written to the path you provide (the `.wav` suffix is added if missing).

## Notes & Troubleshooting
- On Windows, `pyttsx3` uses SAPI; ensure at least one voice is installed (Windows usually has one by default).
- If the output file is empty or not created, try:
  - Updating pip and reinstalling deps: `python -m pip install --upgrade pip` then `pip install -r requirements.txt`.
  - Ensuring the output directory exists (the script creates it automatically, but verify permissions).
- This prototype adjusts rate/volume only. For richer emotional prosody, consider neural TTS libraries (e.g., Coqui TTS, edge-tts) and style embeddings.

## What’s Included
- Minimal CLI with input validation and simple style control.
- Clear separation of parsing, synthesis, and preset application.