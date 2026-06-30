# Portfolio Entry

## Title

Video Goals Extractor - أداة استخراج أهداف الفيديوهات التعليمية

## Short Description

أداة محلية تساعد على استخراج صور السلايدات والأهداف المكتوبة من فيديوهات الكورسات، مع إمكانية عرض الكابشن القريب من نفس اللحظة وتصدير النتائج كجدول وتقرير.

## Work Description

طورت أداة Python قابلة للتشغيل محليا من خلال واجهة ويب أو أوامر CLI. يدخل المستخدم رابط فيديو أو قائمة تشغيل من YouTube، ثم تختار الأداة لقطة من كل فيديو عند ثانية محددة، وتستخرج النص الظاهر في الصورة باستخدام OCR المحلي أو Claude Vision عند توفر مفتاح API.

تعرض الواجهة النتائج داخل جدول واضح يحتوي عنوان الفيديو، الثانية التي تم استخراج اللقطة منها، الأهداف أو النصوص الظاهرة داخل السلايد، والكابشن القريب من نفس اللحظة عند توفره. كما توفر الأداة روابط لتحميل النتائج بصيغة CSV وHTML Report.

## Features

- Local FastAPI web app.
- Polished Arabic-friendly interface.
- CLI commands for automation.
- YouTube video and playlist support through yt-dlp.
- Slide screenshot extraction through FFmpeg.
- Arabic and English OCR support through Tesseract.
- Optional Claude Vision extraction for better accuracy.
- Optional caption extraction near the selected timestamp.
- Downloadable CSV and HTML reports.
- JSON and Markdown output files.
- Clean GitHub-ready project structure.

## Suggested Thumbnail

استخدم لقطة شاشة من واجهة الموقع المحلي بعد ظهور جدول النتائج، أو صورة فيها شاشة تعرض سلايد تعليمي مع اسم Video Goals Extractor.

## Skills

Python, FastAPI, OCR, Tesseract, FFmpeg, yt-dlp, JSON, Markdown, CLI Tools, Local Web Server, GitHub, UI Design.
