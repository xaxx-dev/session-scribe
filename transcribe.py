"""Transcribe a session recording locally. Audio never leaves this machine.

Usage:
    python transcribe.py path/to/recording.m4a
    python transcribe.py path/to/recording.m4a --model base --name session-01

Writes sessions/<name>/transcript.txt (readable, with timestamps) and
sessions/<name>/transcript.json (segments, for later steps like recaps).
"""

import argparse
import json
import sys
import time
from pathlib import Path

from faster_whisper import WhisperModel

MODELS_DIR = Path(__file__).parent / "models"
SESSIONS_DIR = Path(__file__).parent / "sessions"

# Exact Hugging Face commits we've checked. Downloads are pinned to these so the
# files can't change underneath us. Verified "small": model.bin SHA-256
# 3e305921506d8872816023e4c273e75d2419fb89b24da97b4fe7bce14170d671
PINNED_REVISIONS = {
    "small": "536b0662742c02347bc0e980a01041f333bce120",
}


def fmt_time(seconds: float) -> str:
    seconds = int(seconds)
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h:d}:{m:02d}:{s:02d}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Transcribe a TTRPG session locally.")
    parser.add_argument("audio", type=Path, help="Audio or video file (mp3, m4a, wav, mkv, mp4, ...)")
    parser.add_argument(
        "--model",
        default="small",
        help="Whisper model size: tiny, base, small (default), medium. Bigger = better but slower.",
    )
    parser.add_argument("--language", default="en", help="Spoken language code (default: en)")
    parser.add_argument("--name", help="Session name for the output folder (default: audio file name)")
    args = parser.parse_args()

    if not args.audio.exists():
        print(f"File not found: {args.audio}", file=sys.stderr)
        return 1

    local_model = MODELS_DIR / args.model
    if not (local_model / "model.bin").exists():
        print(
            f"Model '{args.model}' isn't in {MODELS_DIR}. Download it first, e.g.:\n"
            f'  .venv\\Scripts\\python -c "from faster_whisper import download_model; '
            f"download_model('{args.model}', output_dir='models/{args.model}', "
            f"revision='{PINNED_REVISIONS.get(args.model, '<commit to pin>')}')\"\n"
            "Then check its SHA-256 before using it.",
            file=sys.stderr,
        )
        return 1

    name = args.name or args.audio.stem
    out_dir = SESSIONS_DIR / name
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Loading '{args.model}' model from {local_model} ...")
    # Load only from the verified local folder: never download at run time.
    # int8 on CPU keeps memory low and speed reasonable on laptops without a GPU.
    model = WhisperModel(str(local_model), device="cpu", compute_type="int8", local_files_only=True)

    start = time.time()
    segments, info = model.transcribe(
        str(args.audio),
        language=args.language,
        vad_filter=True,  # skip silence: faster, and fewer made-up words in quiet stretches
        beam_size=5,
    )
    total = info.duration
    print(f"Audio length: {fmt_time(total)}. Transcribing...")

    results = []
    with open(out_dir / "transcript.txt", "w", encoding="utf-8") as txt:
        for seg in segments:
            line = f"[{fmt_time(seg.start)}] {seg.text.strip()}"
            txt.write(line + "\n")
            txt.flush()  # so you can peek at the file while it runs
            results.append({"start": round(seg.start, 2), "end": round(seg.end, 2), "text": seg.text.strip()})

            elapsed = time.time() - start
            done = seg.end / total if total else 0
            eta = (elapsed / done - elapsed) if done > 0 else 0
            print(
                f"\r  {done:6.1%}  elapsed {fmt_time(elapsed)}  remaining ~{fmt_time(eta)}",
                end="",
                flush=True,
            )

    elapsed = time.time() - start
    with open(out_dir / "transcript.json", "w", encoding="utf-8") as f:
        json.dump(
            {"source": args.audio.name, "model": args.model, "duration": total, "segments": results},
            f,
            indent=2,
        )

    speed = total / elapsed if elapsed else 0
    print(f"\nDone in {fmt_time(elapsed)} ({speed:.1f}x real time).")
    print(f"Transcript: {out_dir / 'transcript.txt'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
