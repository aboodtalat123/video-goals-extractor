from __future__ import annotations

import base64
import json
import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any


ROOT = Path.cwd()
DEFAULT_MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-opus-4-5")
DEFAULT_TESSERACT_EXE = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")


@dataclass(frozen=True)
class ProcessOptions:
    url: str
    second: int = 12
    limit: int | None = None
    output: Path = Path("course_objectives.json")
    model: str = DEFAULT_MODEL
    start: int | None = None
    end: int | None = None
    engine: str = "auto"
    frames_dir: Path = Path("claude-frames")
    tessdata_dir: Path = Path("tessdata")
    include_captions: bool = False


def run(cmd: list[str], timeout: int = 120) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def require_tool(name: str) -> bool:
    found = shutil.which(name) is not None
    print(f"{name}: {'OK' if found else 'MISSING'}")
    return found


def check_environment(tessdata_dir: Path = Path("tessdata")) -> int:
    ok = True
    ok = require_tool("yt-dlp") and ok
    ok = require_tool("ffmpeg") and ok

    if DEFAULT_TESSERACT_EXE.exists():
        print(f"tesseract: OK ({DEFAULT_TESSERACT_EXE})")
    elif shutil.which("tesseract"):
        print("tesseract: OK")
    else:
        print("tesseract: MISSING")
        ok = False

    for lang in ["eng.traineddata", "ara.traineddata"]:
        lang_path = tessdata_dir / lang
        print(f"{lang_path}: {'OK' if lang_path.exists() else 'MISSING'}")

    try:
        import anthropic  # noqa: F401

        print("python package anthropic: OK")
    except Exception:
        print("python package anthropic: MISSING")

    print(f"ANTHROPIC_API_KEY: {'OK' if os.environ.get('ANTHROPIC_API_KEY') else 'MISSING'}")
    return 0 if ok else 1


def get_videos(url: str, limit: int | None = None) -> list[dict[str, str]]:
    print(f"Reading playlist/video: {url}")
    result = run(
        [
            "yt-dlp",
            "--flat-playlist",
            "--yes-playlist",
            "--print",
            "%(playlist_index)s\t%(id)s\t%(title)s\t%(webpage_url)s",
            "--no-warnings",
            url,
        ],
        timeout=180,
    )
    if result.returncode != 0:
        raise RuntimeError(f"yt-dlp failed:\n{result.stderr}")

    videos: list[dict[str, str]] = []
    for raw_line in result.stdout.splitlines():
        parts = raw_line.split("\t")
        if len(parts) < 4:
            continue
        index, video_id, title, video_url = parts[:4]
        if not video_url.startswith("http"):
            video_url = f"https://www.youtube.com/watch?v={video_id}"
        videos.append({"index": index, "id": video_id, "title": title, "url": video_url})

    if limit:
        videos = videos[:limit]

    print(f"Found {len(videos)} video(s)")
    return videos


def slice_videos(
    videos: list[dict[str, str]],
    start: int | None,
    end: int | None,
) -> list[dict[str, str]]:
    if start is None and end is None:
        return videos

    selected = []
    for pos, video in enumerate(videos, 1):
        if start is not None and pos < start:
            continue
        if end is not None and pos > end:
            continue
        selected.append(video)

    print(f"Selected {len(selected)} video(s) after range filter")
    return selected


def get_direct_video_url(video_url: str) -> str:
    result = run(["yt-dlp", "--no-playlist", "-f", "best[ext=mp4]/best", "-g", video_url], timeout=120)
    if result.returncode != 0:
        raise RuntimeError(f"yt-dlp direct URL failed:\n{result.stderr}")

    direct = result.stdout.splitlines()[0].strip()
    if not direct:
        raise RuntimeError("yt-dlp returned an empty direct video URL")
    return direct


def grab_frame(video: dict[str, str], second: int, frames_dir: Path) -> Path:
    frames_dir.mkdir(exist_ok=True)
    frame_path = frames_dir / f"{video['index']}-{video['id']}-second-{second}.jpg"
    direct_url = get_direct_video_url(video["url"])
    result = run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-ss",
            str(second),
            "-i",
            direct_url,
            "-frames:v",
            "1",
            "-q:v",
            "2",
            str(frame_path),
        ],
        timeout=120,
    )
    if result.returncode != 0 or not frame_path.exists():
        raise RuntimeError(f"ffmpeg failed:\n{result.stderr}")
    return frame_path


def image_to_base64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("utf-8")


def parse_json_objectives(text: str) -> list[str]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`").replace("json", "", 1).strip()

    try:
        data = json.loads(cleaned)
        objectives = data.get("objectives", [])
        if isinstance(objectives, list):
            return [str(item).strip() for item in objectives if str(item).strip()]
    except json.JSONDecodeError:
        pass

    return [cleaned] if cleaned else ["No readable text returned"]


def extract_with_claude(image_b64: str, title: str, model: str) -> list[str]:
    try:
        import anthropic
    except Exception as exc:
        raise RuntimeError("Install the anthropic package first: pip install anthropic") from exc

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError('ANTHROPIC_API_KEY is missing. In PowerShell run: $env:ANTHROPIC_API_KEY="sk-ant-..."')

    prompt = (
        "This is a screenshot from a course video titled: "
        f"{title}\n\n"
        "Extract the course objectives or the visible agenda items from the image. "
        "Return JSON only, with this exact shape: "
        '{"objectives":["first objective","second objective"]}. '
        "If no objectives are visible, list what is visible. "
        "If the image is unclear, return: "
        '{"objectives":["image is unclear at this timestamp"]}.'
    )
    client = anthropic.Anthropic(api_key=api_key)
    message = client.messages.create(
        model=model,
        max_tokens=1024,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/jpeg",
                            "data": image_b64,
                        },
                    },
                    {"type": "text", "text": prompt},
                ],
            }
        ],
    )
    return parse_json_objectives(message.content[0].text)


def extract_with_tesseract(frame_path: Path, tessdata_dir: Path) -> list[str]:
    exe = DEFAULT_TESSERACT_EXE if DEFAULT_TESSERACT_EXE.exists() else shutil.which("tesseract")
    if not exe:
        raise RuntimeError("Tesseract is not installed or not found")

    text_base = frame_path.with_suffix("")
    result = run(
        [
            str(exe),
            str(frame_path),
            str(text_base),
            "--tessdata-dir",
            str(tessdata_dir),
            "-l",
            "ara+eng",
            "--psm",
            "6",
        ],
        timeout=60,
    )
    if result.returncode != 0:
        raise RuntimeError(f"tesseract failed:\n{result.stderr}")

    text_path = text_base.with_suffix(".txt")
    text = text_path.read_text(encoding="utf-8", errors="replace") if text_path.exists() else ""
    lines = []
    for line in text.splitlines():
        cleaned = line.strip(" -â€¢\t\r\n")
        if cleaned and len(cleaned) > 1:
            lines.append(cleaned)
    return lines or ["No readable text found at this timestamp"]


def parse_vtt_timestamp(value: str) -> float:
    parts = value.strip().split(":")
    if len(parts) == 2:
        minutes, seconds = parts
        return int(minutes) * 60 + float(seconds)
    if len(parts) == 3:
        hours, minutes, seconds = parts
        return int(hours) * 3600 + int(minutes) * 60 + float(seconds)
    return 0.0


def clean_vtt_text(value: str) -> str:
    cleaned = re.sub(r"<[^>]+>", "", value)
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.strip()


def extract_caption_from_vtt(vtt_path: Path, second: int, window: int = 20) -> str:
    text = vtt_path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    snippets: list[str] = []

    for index, line in enumerate(lines):
        if "-->" not in line:
            continue
        start_raw, end_raw = line.split("-->", 1)
        start = parse_vtt_timestamp(start_raw.strip())
        end = parse_vtt_timestamp(end_raw.split()[0].strip())
        if end < second - window or start > second + window:
            continue

        cue_lines = []
        cursor = index + 1
        while cursor < len(lines) and lines[cursor].strip():
            cue_lines.append(lines[cursor])
            cursor += 1

        cue_text = clean_vtt_text(" ".join(cue_lines))
        if cue_text and cue_text not in snippets:
            snippets.append(cue_text)

    return " ".join(snippets).strip()


def get_caption_snippet(video_url: str, second: int) -> str:
    with tempfile.TemporaryDirectory() as temp_dir:
        output_template = str(Path(temp_dir) / "%(id)s.%(ext)s")
        result = run(
            [
                "yt-dlp",
                "--skip-download",
                "--write-subs",
                "--write-auto-subs",
                "--sub-langs",
                "ar.*,en.*",
                "--sub-format",
                "vtt",
                "--output",
                output_template,
                "--no-warnings",
                video_url,
            ],
            timeout=120,
        )
        if result.returncode != 0:
            return ""

        candidates = sorted(Path(temp_dir).glob("*.vtt"))
        for candidate in candidates:
            snippet = extract_caption_from_vtt(candidate, second)
            if snippet:
                return snippet

    return ""


def save_outputs(results: list[dict[str, Any]], output_json: Path) -> None:
    output_json.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = ["# Course Objectives", ""]
    for i, item in enumerate(results, 1):
        lines.append(f"## {i}. {item['title']}")
        lines.append("")
        lines.append(f"URL: {item['url']}")
        lines.append("")
        lines.append(f"Screenshot: {item['frame']}")
        lines.append("")
        for objective in item["objectives"]:
            lines.append(f"- {objective}")
        lines.append("")

    output_json.with_suffix(".md").write_text("\n".join(lines), encoding="utf-8")


def process(options: ProcessOptions) -> list[dict[str, Any]]:
    if options.engine not in {"auto", "claude", "tesseract"}:
        raise ValueError("engine must be one of: auto, claude, tesseract")

    videos = slice_videos(get_videos(options.url, options.limit), options.start, options.end)
    results: list[dict[str, Any]] = []
    use_claude = options.engine == "claude" or (options.engine == "auto" and bool(os.environ.get("ANTHROPIC_API_KEY")))

    for pos, video in enumerate(videos, 1):
        print(f"[{pos}/{len(videos)}] {video['title']}")
        try:
            frame_path = grab_frame(video, options.second, options.frames_dir)
            print(f"  Frame: {frame_path}")
            if use_claude:
                objectives = extract_with_claude(image_to_base64(frame_path), video["title"], options.model)
                used_engine = "claude"
            else:
                objectives = extract_with_tesseract(frame_path, options.tessdata_dir)
                used_engine = "tesseract"
            caption = get_caption_snippet(video["url"], options.second) if options.include_captions else ""
            for objective in objectives:
                print(f"  - {objective}")
        except Exception as exc:
            frame_path = Path("")
            objectives = [f"ERROR: {exc}"]
            caption = ""
            used_engine = options.engine
            print(f"  ERROR: {exc}")

        results.append(
            {
                "title": video["title"],
                "url": video["url"],
                "second": options.second,
                "engine": used_engine,
                "frame": str(frame_path),
                "objectives": objectives,
                "caption": caption,
            }
        )

    save_outputs(results, options.output)
    print(f"Saved JSON: {options.output}")
    print(f"Saved Markdown: {options.output.with_suffix('.md')}")
    return results
