from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable, Optional, Sequence

MODEL_CHOICES = (
    "tiny",
    "base",
    "small",
    "medium",
    "large-v1",
    "large-v2",
    "large-v3",
)

FORMAT_CHOICES = ("plain", "dokuwiki")


@dataclass(frozen=True)
class TranscriptionOptions:
    audio_path: Path
    output_file: Path
    model: str
    compute_type: str
    verbose: bool
    copy: bool
    nodelete: bool
    output_format: str


def default_output_path(audio_path: Path, now: Optional[datetime] = None) -> Path:
    """Return the default transcript path: YYYY_MM_DD_inputfilename.txt."""
    current_time = now or datetime.now()
    output_name = f"{current_time.strftime('%Y_%m_%d')}_{audio_path.stem}.txt"
    return audio_path.with_name(output_name)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="speechscribe",
        description="Transcribe audio files using faster-whisper",
    )

    # Allow either:
    #   speechscribe audio.wav
    # OR
    #   speechscribe --input audio.wav
    parser.add_argument(
        "audio_file",
        nargs="?",
        help="Audio file to transcribe",
    )

    parser.add_argument(
        "--input",
        "-i",
        dest="input_file",
        help="Audio file to transcribe",
    )

    parser.add_argument(
        "--model",
        default="medium",
        choices=MODEL_CHOICES,
        help="Whisper model size (default: medium)",
    )

    parser.add_argument(
        "--compute-type",
        default="int8",
        help="Compute type for inference (default: int8)",
    )

    parser.add_argument(
        "--output",
        "-o",
        help="Custom output transcript filename",
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print timestamped segments while transcribing",
    )

    parser.add_argument(
        "--copy",
        action="store_true",
        help="At the end copy the transcript into the clipboard (requires pbcopy)",
    )

    parser.add_argument(
        "--nodelete",
        action="store_true",
        help="Do not ask to delete the original input file after transcription",
    )

    parser.add_argument(
        "--format",
        choices=FORMAT_CHOICES,
        default="plain",
        help="Output formatting style (default: plain)",
    )

    return parser


def parse_options(argv: Optional[Sequence[str]] = None) -> TranscriptionOptions:
    parser = build_parser()
    args = parser.parse_args(argv)

    # Prefer --input if provided.
    audio_file = args.input_file or args.audio_file

    if not audio_file:
        parser.error("No input audio file provided")

    audio_path = Path(audio_file).expanduser()

    if not audio_path.exists():
        parser.error(f"File not found: {audio_path}")

    output_file = Path(args.output).expanduser() if args.output else default_output_path(audio_path)

    return TranscriptionOptions(
        audio_path=audio_path,
        output_file=output_file,
        model=args.model,
        compute_type=args.compute_type,
        verbose=args.verbose,
        copy=args.copy,
        nodelete=args.nodelete,
        output_format=args.format,
    )


def _copy_file_to_clipboard(output_file: Path) -> None:
    pbcopy = shutil.which("pbcopy")
    if not pbcopy:
        raise RuntimeError("--copy requires pbcopy, but pbcopy was not found on PATH")

    with output_file.open("rb") as transcript:
        subprocess.run([pbcopy], stdin=transcript, check=True)


def _maybe_delete_audio(audio_path: Path, nodelete: bool) -> None:
    if nodelete:
        return

    if not sys.stdin.isatty():
        print("Original file kept because this is not an interactive terminal.")
        return

    response = input(f"Delete original input file '{audio_path}'? [Y/n]: ").strip().lower()

    if response in ("", "y", "yes"):
        audio_path.unlink()
        print(f"Deleted: {audio_path}")
    else:
        print("Original file kept")


def _load_whisper_model(model_name: str, compute_type: str):
    # Import lazily so `speechscribe --help` remains fast and simple.
    from faster_whisper import WhisperModel

    return WhisperModel(model_name, compute_type=compute_type)


def _format_transcript_lines(
    segments: Iterable[object],
    audio_path: Path,
    output_format: str,
    verbose: bool,
) -> list[str]:
    full_text: list[str] = []

    if output_format == "dokuwiki":
        title_date = datetime.now().strftime("%Y-%m-%d")
        # Preserves the heading style from the original script.
        full_text.append(f"# {title_date} {audio_path.stem}\n")

    for segment in segments:
        start = getattr(segment, "start")
        end = getattr(segment, "end")
        text = getattr(segment, "text")
        line = f"[{start:.2f} -> {end:.2f}] {text}"

        if verbose:
            print(line)

        full_text.append(text.strip())

    return full_text


def transcribe(options: TranscriptionOptions) -> Path:
    model = _load_whisper_model(options.model, options.compute_type)
    segments, info = model.transcribe(str(options.audio_path))

    print(f"Detected language: {info.language}")

    full_text = _format_transcript_lines(
        segments=segments,
        audio_path=options.audio_path,
        output_format=options.output_format,
        verbose=options.verbose,
    )

    options.output_file.parent.mkdir(parents=True, exist_ok=True)
    options.output_file.write_text("\n".join(full_text), encoding="utf-8")

    print(f"\nTranscript saved to: {options.output_file}")

    if options.copy:
        _copy_file_to_clipboard(options.output_file)
        print(f"Contents of {options.output_file} copied to clipboard")

    _maybe_delete_audio(options.audio_path, options.nodelete)

    return options.output_file


def main(argv: Optional[Sequence[str]] = None) -> int:
    options = parse_options(argv)
    transcribe(options)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
