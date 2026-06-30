# Local Run Guide

## 1. Install System Tools

```powershell
winget install Python.Python.3.12
winget install yt-dlp.yt-dlp
winget install Gyan.FFmpeg
winget install UB-Mannheim.TesseractOCR
```

أغلق PowerShell وافتحه من جديد بعد التثبيت.

## 2. Open Project Folder

Open PowerShell inside the extracted project folder.

## 3. Start The Local Web App

```powershell
.\start-local-web.ps1
```

For non-programmers, double-click:

```text
شغّل-البرنامج.bat
```

افتح:

```text
http://127.0.0.1:8000
```

إذا كان البورت 8000 مشغولا، سيستخدم السكربت:

```text
http://127.0.0.1:8001
```

## 4. Run From CLI

```powershell
py -3 -m pip install -e .
py -3 -m course_slide_extractor "YOUTUBE_URL" --second 12 --engine auto --output course_objectives.json
```

مع محاولة إضافة الكابشن:

```powershell
py -3 -m course_slide_extractor "YOUTUBE_URL" --second 12 --captions
```
