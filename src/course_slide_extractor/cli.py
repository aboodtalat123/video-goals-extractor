from __future__ import annotations

import argparse
from pathlib import Path

from .core import DEFAULT_MODEL, ProcessOptions, check_environment, process


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Extract video slide screenshots and learning goals from YouTube.")
    parser.add_argument("url", nargs="?", help="YouTube playlist or video URL")
    parser.add_argument("--second", type=int, default=12, help="Frame timestamp in seconds")
    parser.add_argument("--limit", type=int, default=None, help="Only process first N videos")
    parser.add_argument("--start", type=int, default=None, help="Start at 1-based playlist item number")
    parser.add_argument("--end", type=int, default=None, help="End at 1-based playlist item number")
    parser.add_argument("--output", default="course_objectives.json", help="Output JSON path")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Anthropic model name")
    parser.add_argument(
        "--engine",
        choices=["auto", "claude", "tesseract"],
        default="auto",
        help="auto uses Claude when ANTHROPIC_API_KEY exists, otherwise local Tesseract OCR",
    )
    parser.add_argument("--frames-dir", default="claude-frames", help="Directory for screenshots")
    parser.add_argument("--tessdata-dir", default="tessdata", help="Directory for Tesseract language files")
    parser.add_argument("--captions", action="store_true", help="Try to include video captions near the selected timestamp")
    parser.add_argument("--check", action="store_true", help="Check tools, Python packages, and API key")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.check:
        return check_environment(Path(args.tessdata_dir))

    if not args.url:
        parser.error("url is required unless you use --check")

    options = ProcessOptions(
        url=args.url,
        second=args.second,
        limit=args.limit,
        output=Path(args.output),
        model=args.model,
        start=args.start,
        end=args.end,
        engine=args.engine,
        frames_dir=Path(args.frames_dir),
        tessdata_dir=Path(args.tessdata_dir),
        include_captions=args.captions,
    )
    process(options)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("Stopped by user")
        raise SystemExit(130)
    except Exception as exc:
        print(f"ERROR: {exc}")
        raise SystemExit(1)
