# GitHub Upload Guide

افتح PowerShell داخل مجلد المشروع بعد فك الضغط أو بعد فتحه من VS Code.

أنشئ repository جديد على GitHub باسم:

```text
video-goals-extractor
```

ثم نفذ:

```powershell
git init
git add .
git status
git commit -m "Create video goals extractor"
git branch -M main
git remote add origin https://github.com/YOUR_USER/video-goals-extractor.git
git push -u origin main
```

بدل `YOUR_USER` باسم حسابك على GitHub.

قبل `git commit` تأكد أن الملفات القديمة الكبيرة لا تظهر في `git status`، مثل:

- `screenshots/`
- `ocr-text/`
- `claude-frames/`
- `testEmp/`
- `tessdata/`

هذه الملفات محلية ومضافة إلى `.gitignore`.
