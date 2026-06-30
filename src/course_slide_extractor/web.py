from __future__ import annotations

import csv
from datetime import datetime
from html import escape
from pathlib import Path
from urllib.parse import quote

from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse

from .core import ProcessOptions, process


app = FastAPI(title="Video Goals Extractor")
REPORTS_DIR = Path("reports")


def page(body: str) -> HTMLResponse:
    return HTMLResponse(
        f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Video Goals Extractor</title>
  <style>
    :root {{
      --ink: #172026;
      --muted: #5f6b73;
      --line: #d8e0e5;
      --paper: #ffffff;
      --bg: #f3f6f5;
      --teal: #0f766e;
      --teal-dark: #115e59;
      --gold: #c28a20;
      --rose: #be123c;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: Arial, "Segoe UI", sans-serif;
      background:
        linear-gradient(135deg, rgba(15, 118, 110, .12), transparent 34%),
        linear-gradient(225deg, rgba(194, 138, 32, .14), transparent 30%),
        var(--bg);
      color: var(--ink);
    }}
    main {{ max-width: 1180px; margin: 0 auto; padding: 28px 18px 44px; }}
    .hero {{
      display: grid;
      grid-template-columns: minmax(0, 1.1fr) minmax(320px, .9fr);
      gap: 22px;
      align-items: stretch;
      margin-bottom: 22px;
    }}
    .headline {{
      min-height: 280px;
      padding: 34px;
      border: 1px solid rgba(15, 118, 110, .18);
      background: rgba(255, 255, 255, .78);
      backdrop-filter: blur(12px);
      border-radius: 8px;
      display: flex;
      flex-direction: column;
      justify-content: center;
    }}
    .eyebrow {{ color: var(--teal); font-weight: 700; margin-bottom: 10px; }}
    h1 {{ font-size: 42px; margin: 0 0 12px; letter-spacing: 0; }}
    .lead {{ color: var(--muted); font-size: 18px; line-height: 1.75; margin: 0; }}
    form {{
      background: var(--paper);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 20px;
      box-shadow: 0 18px 50px rgba(23, 32, 38, .08);
    }}
    label {{ display: block; margin-top: 13px; font-weight: 700; }}
    input, select, button {{
      width: 100%;
      padding: 11px 12px;
      margin-top: 7px;
      border: 1px solid var(--line);
      border-radius: 6px;
      background: white;
      color: var(--ink);
      font: inherit;
    }}
    .grid {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; }}
    .checkrow {{
      display: flex;
      gap: 10px;
      align-items: center;
      padding: 12px;
      margin-top: 14px;
      border: 1px dashed var(--line);
      border-radius: 6px;
      color: var(--muted);
    }}
    .checkrow input {{ width: auto; margin: 0; }}
    button {{
      margin-top: 16px;
      border: 0;
      background: var(--teal);
      color: white;
      font-weight: 800;
      cursor: pointer;
    }}
    button:hover {{ background: var(--teal-dark); }}
    button:disabled {{ opacity: .65; cursor: wait; }}
    .status {{ color: var(--muted); margin: 18px 0; }}
    .error {{ color: var(--rose); font-weight: 700; }}
    .stats {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin: 16px 0; }}
    .stat, .downloads, .table-wrap {{
      background: var(--paper);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 16px;
    }}
    .stat strong {{ display: block; font-size: 28px; color: var(--teal); }}
    .stat span {{ color: var(--muted); }}
    .downloads {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }}
    .downloads a {{
      display: inline-block;
      padding: 10px 14px;
      border-radius: 6px;
      background: #eff7f5;
      color: var(--teal-dark);
      text-decoration: none;
      font-weight: 800;
      border: 1px solid rgba(15, 118, 110, .2);
    }}
    table {{ width: 100%; border-collapse: collapse; table-layout: fixed; }}
    th, td {{ border-bottom: 1px solid var(--line); padding: 13px; vertical-align: top; text-align: right; }}
    th {{ color: var(--teal-dark); background: #f5faf9; }}
    td {{ line-height: 1.7; overflow-wrap: anywhere; }}
    .title-cell {{ font-weight: 800; }}
    .timestamp {{ color: var(--gold); font-weight: 800; white-space: nowrap; }}
    .thumb {{ width: 160px; max-width: 100%; border: 1px solid var(--line); border-radius: 6px; display: block; }}
    .summary {{ margin-top: 18px; }}
    .summary li {{ margin: 9px 0; line-height: 1.7; }}
    .hidden {{ display: none; }}
    @media (max-width: 900px) {{
      .hero {{ grid-template-columns: 1fr; }}
      h1 {{ font-size: 32px; }}
      .stats {{ grid-template-columns: 1fr; }}
      .grid {{ grid-template-columns: 1fr; }}
      table, thead, tbody, th, td, tr {{ display: block; }}
      thead {{ display: none; }}
      tr {{ border: 1px solid var(--line); border-radius: 8px; margin-bottom: 12px; overflow: hidden; }}
      td {{ border-bottom: 0; }}
      td::before {{ content: attr(data-label); display: block; color: var(--teal-dark); font-weight: 800; margin-bottom: 4px; }}
    }}
  </style>
</head>
<body>
  <main>
    {body}
  </main>
</body>
</html>"""
    )


@app.get("/", response_class=HTMLResponse)
def home() -> HTMLResponse:
    return page(
        """<section class="hero">
  <div class="headline">
    <div class="eyebrow">أداة محلية لتحليل فيديوهات الكورسات</div>
    <h1>Video Goals Extractor</h1>
    <p class="lead">استخرج صورة السلايد، الأهداف المكتوبة، والكابشن القريب من نفس اللحظة، ثم حمّل النتائج كتقرير مرتب.</p>
  </div>
  <form id="extract-form">
    <label>رابط YouTube video أو playlist</label>
    <input name="url" required placeholder="https://www.youtube.com/watch?v=...">
    <div class="grid">
      <div><label>الثانية</label><input name="second" type="number" value="12" min="0"></div>
      <div><label>من الفيديو رقم</label><input name="start" type="number" min="1"></div>
      <div><label>إلى الفيديو رقم</label><input name="end" type="number" min="1"></div>
    </div>
    <label>محرك استخراج النص</label>
    <select name="engine">
      <option value="auto">auto</option>
      <option value="tesseract">tesseract</option>
      <option value="claude">claude</option>
    </select>
    <label>اسم ملف النتيجة</label>
    <input name="output" value="course_objectives.json">
    <label class="checkrow"><input name="include_captions" type="checkbox" value="true"> حاول إضافة الكابشن حول نفس الثانية</label>
    <button id="submit-button" type="submit">ابدأ الاستخراج</button>
  </form>
</section>
<p id="status" class="status"></p>
<section id="stats" class="stats hidden">
  <div class="stat"><strong id="count-results">0</strong><span>نتيجة</span></div>
  <div class="stat"><strong id="count-captions">0</strong><span>كابشن متوفر</span></div>
  <div class="stat"><strong id="output-name">-</strong><span>ملف JSON</span></div>
</section>
<section id="downloads" class="downloads hidden"></section>
<section id="table-section" class="table-wrap hidden">
  <table>
    <thead>
      <tr>
        <th style="width: 24%">عنوان الفيديو</th>
        <th style="width: 9%">الثانية</th>
        <th style="width: 29%">الأهداف المستخرجة من اللقطة</th>
        <th style="width: 26%">الكابشن القريب</th>
        <th style="width: 12%">الصورة</th>
      </tr>
    </thead>
    <tbody id="results-body"></tbody>
  </table>
</section>
<section id="summary" class="table-wrap summary hidden">
  <h2>الخلاصة النهائية</h2>
  <ol id="summary-list"></ol>
</section>
<script>
const form = document.getElementById("extract-form");
const button = document.getElementById("submit-button");
const statusEl = document.getElementById("status");
const statsEl = document.getElementById("stats");
const downloadsEl = document.getElementById("downloads");
const tableSection = document.getElementById("table-section");
const resultsBody = document.getElementById("results-body");
const summaryEl = document.getElementById("summary");
const summaryList = document.getElementById("summary-list");
const countResults = document.getElementById("count-results");
const countCaptions = document.getElementById("count-captions");
const outputName = document.getElementById("output-name");

function clearResults() {
  resultsBody.innerHTML = "";
  summaryList.innerHTML = "";
  downloadsEl.innerHTML = "";
  statsEl.classList.add("hidden");
  downloadsEl.classList.add("hidden");
  tableSection.classList.add("hidden");
  summaryEl.classList.add("hidden");
}

function cell(label, value, className = "") {
  const td = document.createElement("td");
  td.dataset.label = label;
  td.className = className;
  td.textContent = value || "-";
  return td;
}

function renderDownloads(downloads) {
  downloadsEl.innerHTML = "";
  const title = document.createElement("strong");
  title.textContent = "تحميل التقرير:";
  downloadsEl.appendChild(title);

  for (const item of downloads) {
    const link = document.createElement("a");
    link.href = item.url;
    link.textContent = item.label;
    link.download = "";
    downloadsEl.appendChild(link);
  }
  downloadsEl.classList.toggle("hidden", downloads.length === 0);
}

function renderResults(payload) {
  clearResults();
  countResults.textContent = payload.results.length;
  countCaptions.textContent = payload.results.filter((item) => item.caption).length;
  outputName.textContent = payload.output || "-";

  for (const item of payload.results) {
    const row = document.createElement("tr");
    row.appendChild(cell("عنوان الفيديو", item.video_title, "title-cell"));
    row.appendChild(cell("الثانية", item.timestamp_seconds, "timestamp"));
    row.appendChild(cell("الأهداف", item.extracted_text));
    row.appendChild(cell("الكابشن", item.caption));

    const imageCell = document.createElement("td");
    imageCell.dataset.label = "الصورة";
    if (item.frame_url) {
      const image = document.createElement("img");
      image.className = "thumb";
      image.src = item.frame_url;
      image.alt = item.video_title;
      imageCell.appendChild(image);
    } else {
      imageCell.textContent = "-";
    }
    row.appendChild(imageCell);
    resultsBody.appendChild(row);

    const summaryItem = document.createElement("li");
    summaryItem.textContent = `${item.video_title}: ${item.extracted_text}`;
    summaryList.appendChild(summaryItem);
  }

  statsEl.classList.remove("hidden");
  tableSection.classList.toggle("hidden", payload.results.length === 0);
  summaryEl.classList.toggle("hidden", payload.results.length === 0);
  renderDownloads(payload.downloads || []);
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  button.disabled = true;
  statusEl.className = "status";
  statusEl.textContent = "جاري الاستخراج... الكابشن قد يضيف وقت إضافي إذا كان مفعلا.";
  clearResults();

  try {
    const response = await fetch("/extract", {
      method: "POST",
      body: new FormData(form),
    });
    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.detail || "فشل الاستخراج");
    }
    statusEl.textContent = `تم استخراج ${payload.results.length} نتيجة وتجهيز التقرير.`;
    renderResults(payload);
  } catch (error) {
    statusEl.className = "error";
    statusEl.textContent = error.message || "حدث خطأ غير متوقع";
  } finally {
    button.disabled = false;
  }
});
</script>"""
    )


def to_frame_result(result: dict) -> dict:
    extracted_text = "\n".join(str(item) for item in result.get("objectives", []))
    frame = result.get("frame") or ""
    normalized_frame = str(frame).replace("\\", "/")
    frame_url = f"/local-file/{quote(normalized_frame)}" if normalized_frame else ""
    return {
        "video_title": result.get("title", ""),
        "timestamp_seconds": result.get("second", 0),
        "extracted_text": extracted_text,
        "caption": result.get("caption", ""),
        "url": result.get("url", ""),
        "engine": result.get("engine", ""),
        "frame": frame,
        "frame_url": frame_url,
    }


def write_reports(results: list[dict], output: str) -> list[dict[str, str]]:
    REPORTS_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    base_name = Path(output).stem or "video-goals"
    csv_path = REPORTS_DIR / f"{base_name}-{stamp}.csv"
    html_path = REPORTS_DIR / f"{base_name}-{stamp}.html"

    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["video_title", "timestamp_seconds", "extracted_text", "caption", "url", "frame"],
        )
        writer.writeheader()
        for item in results:
            writer.writerow({key: item.get(key, "") for key in writer.fieldnames})

    rows = []
    for item in results:
        rows.append(
            "<tr>"
            f"<td>{escape(str(item.get('video_title', '')))}</td>"
            f"<td>{escape(str(item.get('timestamp_seconds', '')))}</td>"
            f"<td>{escape(str(item.get('extracted_text', '')))}</td>"
            f"<td>{escape(str(item.get('caption', '')))}</td>"
            f"<td>{escape(str(item.get('url', '')))}</td>"
            "</tr>"
        )

    html_path.write_text(
        f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8">
  <title>Video Goals Report</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 32px; color: #172026; }}
    table {{ width: 100%; border-collapse: collapse; }}
    th, td {{ border: 1px solid #d8e0e5; padding: 10px; vertical-align: top; text-align: right; }}
    th {{ background: #f5faf9; color: #115e59; }}
  </style>
</head>
<body>
  <h1>Video Goals Extractor Report</h1>
  <table>
    <thead>
      <tr><th>عنوان الفيديو</th><th>الثانية</th><th>الأهداف</th><th>الكابشن</th><th>الرابط</th></tr>
    </thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
</body>
</html>""",
        encoding="utf-8",
    )

    return [
        {"label": "CSV للجدول", "url": f"/download/{quote(str(csv_path).replace('\\', '/'))}"},
        {"label": "HTML Report", "url": f"/download/{quote(str(html_path).replace('\\', '/'))}"},
    ]


@app.post("/extract")
def extract(
    url: str = Form(...),
    second: int = Form(12),
    start: int | None = Form(None),
    end: int | None = Form(None),
    engine: str = Form("auto"),
    output: str = Form("course_objectives.json"),
    include_captions: bool = Form(False),
) -> JSONResponse:
    try:
        raw_results = process(
            ProcessOptions(
                url=url,
                second=second,
                start=start,
                end=end,
                engine=engine,
                output=Path(output),
                include_captions=include_captions,
            )
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    results = [to_frame_result(result) for result in raw_results]
    summary = [item["extracted_text"] for item in results if item["extracted_text"]]
    downloads = write_reports(results, output)
    return JSONResponse({"results": results, "summary": summary, "output": output, "downloads": downloads})


@app.get("/local-file/{file_path:path}")
def local_file(file_path: str) -> FileResponse:
    return safe_file_response(file_path)


@app.get("/download/{file_path:path}")
def download(file_path: str) -> FileResponse:
    return safe_file_response(file_path, attachment=True)


def safe_file_response(file_path: str, attachment: bool = False) -> FileResponse:
    root = Path.cwd().resolve()
    target = Path(file_path).resolve()
    if root != target and root not in target.parents:
        raise HTTPException(status_code=404, detail="File not found")
    if not target.exists() or not target.is_file():
        raise HTTPException(status_code=404, detail="File not found")
    filename = target.name if attachment else None
    return FileResponse(target, filename=filename)


def main() -> None:
    import uvicorn

    uvicorn.run("course_slide_extractor.web:app", host="127.0.0.1", port=8000, reload=True)
