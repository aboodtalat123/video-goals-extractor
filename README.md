# Video Goals Extractor

Video Goals Extractor is a local web app and CLI tool that extracts slide screenshots, visible learning goals, and optional captions from course videos.

الفكرة ببساطة: يدخل المستخدم رابط فيديو أو Playlist من YouTube، فتأخذ الأداة لقطة من كل فيديو عند ثانية محددة، تقرأ النص الظاهر في الصورة، وتحاول جلب الكابشن القريب من نفس اللحظة إذا كان متوفرا. في النهاية تعرض النتائج داخل جدول مرتب وتوفر ملفات تحميل جاهزة.

## What It Does

- Extracts one frame from each video at a selected timestamp.
- Reads Arabic and English text using local OCR.
- Supports YouTube videos and playlists.
- Displays results in a polished local web interface.
- Shows video title, timestamp, screenshot, extracted goals, and optional captions.
- Downloads a clean CSV table and an HTML report.
- Generates JSON and Markdown output files.
- Can use Claude Vision when `ANTHROPIC_API_KEY` is available.

## Project Structure

```text
video-goals-extractor/
├─ src/
│  └─ course_slide_extractor/
│     ├─ core.py
│     ├─ cli.py
│     ├─ web.py
│     ├─ __main__.py
│     └─ __init__.py
├─ docs/
│  ├─ github-upload.md
│  ├─ local-run.md
│  └─ portfolio-entry.md
├─ examples/
│  └─ sample-output.json
├─ .env.example
├─ .gitignore
├─ pyproject.toml
├─ requirements.txt
├─ run-web.ps1
├─ start-local-web.ps1
└─ README.md
```

## Requirements

Install the system tools on Windows:

```powershell
winget install Python.Python.3.12
winget install yt-dlp.yt-dlp
winget install Gyan.FFmpeg
winget install UB-Mannheim.TesseractOCR
```

Close PowerShell and open it again after installation.

## Quick Start For Non-Programmers

1. Download the project from GitHub as a ZIP file, or clone it with Git.
2. Extract the ZIP file anywhere on your computer.
3. Open the project folder.
4. Double-click:

```text
شغّل-البرنامج.bat
```

5. Wait until the browser opens automatically.

The first run may take a few minutes because it checks and installs the required tools, creates a local Python environment, and installs the app dependencies.

## Run The Local Web App

Open PowerShell in the project folder, then run:

```powershell
.\start-local-web.ps1
```

For a full one-click setup that also checks system requirements, run:

```powershell
.\install.ps1
```

The script opens the app automatically. Usually it runs on:

```text
http://127.0.0.1:8000
```

If port 8000 is busy, it uses:

```text
http://127.0.0.1:8001
```

## Run From CLI

Install the project locally:

```powershell
py -3 -m pip install -e .
```

Check the environment:

```powershell
py -3 -m course_slide_extractor --check
```

Extract from a video or playlist:

```powershell
py -3 -m course_slide_extractor "YOUTUBE_URL" --second 12 --engine auto --output course_objectives.json
```

Include captions when available:

```powershell
py -3 -m course_slide_extractor "YOUTUBE_URL" --second 12 --captions
```

## Output

The tool creates:

- `claude-frames/`: screenshots extracted from videos.
- `reports/`: downloadable CSV and HTML reports.
- `course_objectives.json`: structured machine-readable output.
- `course_objectives.md`: readable Markdown summary.

The web endpoint `/extract` returns data like:

```json
{
  "results": [
    {
      "video_title": "Course video title",
      "timestamp_seconds": 12,
      "extracted_text": "Text extracted from the slide",
      "caption": "Caption near the selected timestamp"
    }
  ],
  "summary": [
    "Text extracted from the slide"
  ]
}
```

## Optional Claude Vision

By default, `--engine auto` uses Claude Vision if an API key exists, otherwise it uses local Tesseract OCR.

PowerShell:

```powershell
$env:ANTHROPIC_API_KEY="sk-ant-..."
py -3 -m course_slide_extractor "YOUTUBE_URL" --engine claude
```

## Upload To GitHub

Create a repository named:

```text
video-goals-extractor
```

Then run:

```powershell
git add .
git commit -m "Create video goals extractor"
git branch -M main
git remote add origin https://github.com/YOUR_USER/video-goals-extractor.git
git push -u origin main
```

Replace `YOUR_USER` with your GitHub username.

## Portfolio Summary

See [docs/portfolio-entry.md](docs/portfolio-entry.md) for a ready-to-copy portfolio description.
