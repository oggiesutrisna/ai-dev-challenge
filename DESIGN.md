# AI Dev Challenge — Emotional Speech Generation

## Part A — System Design

### 1) Pipeline Overview
- **[Input acquisition]**
  - Accept raw text or Markdown.
  - Optional metadata: target voice, emotion/style (neutral, excited, sad, calm), speaking rate, pitch, language/locale.
- **[Text normalization]**
  - Clean punctuation, expand numerals and abbreviations, resolve acronyms.
  - Basic sentence segmentation for better breath groups and prosody.
- **[Linguistic/Prosody features]**
  - Grapheme-to-phoneme (G2P), phoneme sequence, stress, phrase breaks.
  - Prosody conditioning vectors: speaking rate, pitch targets, energy, emotion embedding.
- **[Acoustic modeling]**
  - Model maps linguistic tokens + prosody/emotion controls to mel-spectrograms or directly to waveform.
- **[Vocoder]**
  - Convert mel-spectrograms to waveform (if acoustic model is spectrogram-based) or skipped if end-to-end.
- **[Post-processing]**
  - Loudness normalization (e.g., -16 LUFS), optional denoise, breath insertion, room tone.
- **[Output]**
  - Return 16‑bit PCM WAV at 22.05/24/48 kHz. Include timing metadata (word/phoneme alignments) if available.

### 2) Model Options and Rationale
- **Tacotron 2 (autoregressive)**
  - Strong naturalness, good prosody; slower inference; classic baseline.
  - Ref: Tacotron 2 paper (Shen et al., 2017) [arXiv:1712.05884].
- **FastSpeech 2 (non‑autoregressive)**
  - Fast, robust, supports duration/pitch/energy predictors; excellent for production.
  - Ref: FastSpeech 2 (Ren et al., 2020) [arXiv:2006.04558].
- **VITS (end‑to‑end)**
  - Single-stage, high-quality, competitive prosody; direct waveform generation.
  - Ref: VITS (Kim et al., 2021) GitHub: jaywalnut310/vits.
- **StyleTTS 2 (state‑of‑the‑art expressivity)**
  - Style diffusion + adversarial training with speech LMs; strong zero-shot/style control.
  - Ref: StyleTTS2 (Liu et al., 2023) [arXiv:2306.07691].
- **Vocoder choices**
  - HiFi‑GAN for fast, high‑fidelity vocoding (if not using end‑to‑end) [arXiv:2010.05646].

Practical pick for MVP: FastSpeech 2 + HiFi‑GAN for speed and controllability. For a premium track: StyleTTS2 or VITS for richer expressivity and simpler stack.

### 3) Emotion and Style Control
- **Categorical emotion embeddings**
  - Train a learnable embedding for {neutral, happy/excited, sad, angry, calm}.
  - Condition the acoustic model on this embedding.
- **Global Style Tokens (GST)**
  - Learn a style token dictionary; select tokens to control speaker style, speaking rate, and energy without labels.
  - Ref: Global Style Tokens (Wang et al., 2018) [arXiv:1803.09017].
- **Prosody transfer (reference encoder)**
  - Provide a short reference audio clip; extract a prosody vector to condition TTS.
  - Useful for matching documentary/narration styles from exemplars.
- **Explicit prosody predictors**
  - Duration, pitch (F0), energy predictors (FastSpeech 2) enable continuous control and style presets.
- **Style diffusion (advanced)**
  - StyleTTS2-style latent diffusion for nuanced, human-level expressivity.

Runtime control strategy for “one-button” app:
- Offer simple presets (Neutral, Enthusiastic, Calm, Sad) mapping to emotion embeddings + pitch/rate/energy targets.
- Advanced tab allows fine-grained sliders for rate, pitch, energy.
- Optional reference audio upload to mimic tone of a provided sample.

### 4) Data Requirements
- **Expressive/Emotional speech corpora**
  - IEMOCAP (acted, multimodal; emotions: angry, excited, happy, sad, etc.).
  - RAVDESS (acted emotions and song; calm, happy, sad, angry, fearful, surprise, disgust, neutral).
  - ESD (Emotional Speech Dataset; multi-speaker, designed for synthesis/voice conversion).
  - EmoV‑DB (emotional voices for TTS; five emotion classes).
- **Narration/neutral corpora for base voice**
  - LibriTTS (585h, multi-speaker) for general TTS pretraining.
  - VCTK (110 speakers) for multi-speaker robustness/voice diversity.
- **Curation**
  - Balance emotions per speaker; remove misaligned/low-SNR clips.
  - Normalize text; align phonemes (Montreal Forced Aligner).
  - Optional: derive valence/arousal annotations using SER classifiers for weak supervision.

Licensing note: ensure datasets permit redistribution/derivatives for the intended deployment. Some may be research-only.

### 5) Training and Evaluation
- **Objective metrics**
  - Intelligibility: ASR-based CER/WER on synthesized audio.
  - Prosody accuracy: F0 RMSE, duration/energy deviation; MCD for spectral distortion.
  - Emotion classification accuracy: off-the-shelf SER classifier agreement with target labels.
- **Subjective tests**
  - MOS/CMOS for naturalness and speaker similarity.
  - Emotion recognition MOS: listeners choose perceived emotion; report confusion matrix.
  - AB tests for style presets versus baselines.
- **Process**
  - Split by speaker and text to avoid leakage; evaluate per-emotion.
  - Include long-form paragraphs to test stability and breath.

### 6) Deployment (“One Button” Tool)
- **Backend API**
  - REST/GraphQL endpoint: POST text + style preset -> returns job ID -> GET audio URL/stream.
  - Stateless synthesis workers with GPU autoscaling; cache identical requests.
  - Streaming via HTTP chunked transfer for faster perceived start.
- **Frontend**
  - Minimal web UI: text area, style dropdown, voice selector, “Generate” button, audio player, and download.
  - Presets: Neutral, Enthusiastic, Calm, Sad; Advanced controls (rate, pitch, energy).
- **Packaging**
  - Containerize with CUDA base; include models and vocoder.
  - Provide a simple CLI and Python SDK.
- **Observability**
  - Logs: latency, errors, cache hits, GPU utilization.
  - Telemetry: MOS proxies (ASR WER), content length, style usage.

### 7) Challenges & Mitigations
- **Emotion data scarcity and label noise**
  - Mitigate with multi-corpus training, weak labels (SER predictions), curriculum learning, and data augmentation.
- **Style leakage between speaker and emotion**
  - Use disentanglement (speaker encoder vs. style encoder), adversarial losses.
- **Prosody stability in long-form narration**
  - Sentence-level chunking with overlap, punctuation-aware pauses, breath synthesis, and prosody smoothing.
- **Inference speed/cost**
  - Non-autoregressive models (FastSpeech 2) and fast vocoders (HiFi‑GAN); quantization; batch/streaming.
- **User expectations and safety**
  - Clear licensing, watermarking, and consent for voice cloning; content filtering for abuse.

### 8) References (selected)
- Tacotron 2: https://arxiv.org/abs/1712.05884
- FastSpeech 2: https://arxiv.org/abs/2006.04558
- VITS: https://github.com/jaywalnut310/vits
- StyleTTS 2: https://arxiv.org/abs/2306.07691
- HiFi‑GAN: https://arxiv.org/abs/2010.05646
- GST (Global Style Tokens): https://arxiv.org/abs/1803.09017
- IEMOCAP: https://sail.usc.edu/iemocap/
- RAVDESS: https://zenodo.org/records/1188976
- ESD: https://hltsingapore.github.io/ESD/
- EmoV‑DB: https://www.openslr.org/115/
- LibriTTS: https://arxiv.org/abs/1904.02882
- VCTK: https://datashare.ed.ac.uk/handle/10283/2950
