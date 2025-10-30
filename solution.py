import argparse
import os
import sys
from pathlib import Path

try:
    import pyttsx3
except Exception as e:
    print(f"Failed to import pyttsx3: {e}", file=sys.stderr)
    sys.exit(1)


def apply_style(engine, style: str) -> None:
    try:
        base_rate = int(engine.getProperty("rate"))
    except Exception:
        base_rate = 180

    # Clamp helper
    def clamp(val, lo, hi):
        return max(lo, min(hi, val))

    style = (style or "neutral").lower()
    if style == "neutral":
        rate = base_rate
        volume = 0.9
    elif style in ("enthusiastic", "excited"):
        rate = int(base_rate * 1.15)
        volume = 1.0
    elif style in ("calm", "narration", "documentary"):
        rate = int(base_rate * 0.9)
        volume = 0.85
    elif style == "sad":
        rate = int(base_rate * 0.85)
        volume = 0.8
    else:
        # Unknown style: fall back to neutral
        rate = base_rate
        volume = 0.9

    try:
        engine.setProperty("rate", clamp(rate, 100, 250))
        engine.setProperty("volume", clamp(volume, 0.0, 1.0))
    except Exception:
        # Best-effort: some engines may not honor properties
        pass


def synthesize(text: str, output_path: Path, style: str) -> None:
    if not text or not text.strip():
        raise ValueError("Text is empty. Provide a non-empty string to synthesize.")

    if output_path.suffix.lower() != ".wav":
        output_path = output_path.with_suffix(".wav")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    engine = pyttsx3.init()

    # Apply style preset
    apply_style(engine, style)

    # Save to WAV
    engine.save_to_file(text, str(output_path))
    engine.runAndWait()

    # Basic validation
    if not output_path.exists() or output_path.stat().st_size == 0:
        raise RuntimeError("Synthesis completed but output file was not created or is empty.")


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description=(
            "Simple TTS prototype: synthesize a text string to a WAV file using pyttsx3."
        )
    )
    parser.add_argument("text", type=str, help="Input text to synthesize")
    parser.add_argument(
        "output",
        type=Path,
        help="Output WAV path (e.g., out.wav). If missing .wav extension, it will be added.",
    )
    parser.add_argument(
        "--style",
        type=str,
        default="neutral",
        choices=["neutral", "enthusiastic", "excited", "calm", "narration", "documentary", "sad"],
        help="Optional style preset (default: neutral)",
    )
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv or sys.argv[1:])
    try:
        synthesize(args.text, Path(args.output), args.style)
        print(f"Wrote: {Path(args.output).with_suffix('.wav')}")
        return 0
    except KeyboardInterrupt:
        print("Interrupted.", file=sys.stderr)
        return 130
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
