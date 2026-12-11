"""Generate current facts from metadata/evidence, then compile LaTeX twice."""

import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
report = ROOT / "report"
build = report / "build"
build.mkdir(exist_ok=True)


def escape(s):
    replace = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replace.get(c, c) for c in str(s))


meta = json.loads((report / "metadata.json").read_text(encoding="utf-8"))
if sum(member["contribution_percent"] for member in meta["members"]) != 100:
    raise SystemExit("Member contributions must sum to 100 percent")
ai = json.loads((ROOT / "evidence/ai_metrics.json").read_text(encoding="utf-8"))
extended_ai = json.loads((ROOT / "evidence/ai_evaluation.json").read_text(encoding="utf-8"))
bench = json.loads((ROOT / "evidence/software_metrics.json").read_text(encoding="utf-8"))
suite = ET.parse(ROOT / "evidence/pytest.xml").getroot().find("testsuite")
if suite is None or int(suite.get("failures", 0)) or int(suite.get("errors", 0)):
    raise SystemExit("Run a successful pytest verification before building the final report")
verification = json.loads((ROOT / "evidence/verification.json").read_text(encoding="utf-8"))
firmware = verification.get("firmware_build", {})
firmware_log = (ROOT / "evidence/firmware_build.log").read_text(encoding="utf-8")
ram = re.search(r"RAM:.*used (\d+) bytes from (\d+) bytes", firmware_log)
flash = re.search(r"Flash:.*used (\d+) bytes from (\d+) bytes", firmware_log)
if (firmware.get("exit_code") != 0 or "standalone" not in firmware.get("command", [])
        or "Processing standalone" not in firmware_log or not ram or not flash):
    raise SystemExit("Record a successful standalone build with scripts/verify.py --firmware first")
macros = {
    "CourseCode": meta["course_code"],
    "ClassCode": meta["class_code"],
    "RepositoryMaintainer": meta["repository_maintainer"],
    "Instructor": meta["instructor"],
    "ReportDate": meta["report_date"],
    "VideoLink": meta["video"],
    "DashboardLink": meta["dashboard"],
    "RepoURL": meta["repository"],
    "TestCount": suite.get("tests"),
    "TestFailures": suite.get("failures"),
    "FirmwareRAM": f"{int(ram[1]):,}",
    "FirmwareFlash": f"{int(flash[1]):,}",
    "FirmwarePartition": f"{int(flash[2]):,}",
    "AIAccuracy": f"{100 * ai['classification']['accuracy']:.2f}",
    "AIPrecision": f"{100 * ai['classification']['1']['precision']:.2f}",
    "AIRecall": f"{100 * ai['classification']['1']['recall']:.2f}",
    "AIFone": f"{ai['classification']['1']['f1-score']:.4f}",
    "AITrainCount": ai["training_normal_samples"],
    "AITestCount": ai["test_samples"],
    "AIShiftFalseAlarm": f"{100 * extended_ai['datasets']['shifted_normal']['isolation_forest']['false_positive_rate']:.2f}",
    "AIRarePrecision": f"{100 * extended_ai['datasets']['rare_anomaly']['isolation_forest']['precision']:.2f}",
    "AIExtendedMean": f"{extended_ai['inference_ms']['mean']:.3f}",
    "AIExtendedPninetyFive": f"{extended_ai['inference_ms']['p95']:.3f}",
}
for i, member in enumerate(meta["members"], 1):
    for key, suffix in [("name", "Name"), ("student_id", "ID"), ("email", "Email"),
                        ("contribution_percent", "Share")]:
        macros[f"Member{'One' if i == 1 else 'Two'}{suffix}"] = member[key]
for prefix, data in [
    ("Ingest", bench["metrics"]["ingest_sqlite_ms"]),
    ("Snapshot", bench["metrics"]["snapshot_ms"]),
    ("Inference", ai["inference_ms"]),
]:
    for key in ["n", "mean", "min", "max", "p95"]:
        macros[prefix + key.capitalize().replace("95", "NinetyFive")] = (
            str(data[key]) if key == "n" else f"{data[key]:.3f}"
        )
cm = ai["confusion_matrix"]
for name, value in zip(
    ["TrueNegative", "FalsePositive", "FalseNegative", "TruePositive"],
    [cm[0][0], cm[0][1], cm[1][0], cm[1][1]],
):
    macros[name] = value
(report / "generated.tex").write_text(
    "\n".join("\\newcommand{\\" + name + "}{" + escape(value) + "}" for name, value in macros.items()) + "\n",
    encoding="utf-8",
)
comparison = [
    r"\begin{longtable}{|P{3.9cm}|P{2.7cm}|r|r|r|r|}",
    r"\caption{Fixed-model comparison on synthetic datasets}\label{tab:ai-comparison}\\",
    r"\hline Dataset & Method & Acc. (\%) & Recall (\%) & FPR (\%) & F1 \\ \hline",
    r"\endfirsthead",
    r"\hline Dataset & Method & Acc. (\%) & Recall (\%) & FPR (\%) & F1 \\ \hline",
    r"\endhead",
]
for key, label in [
    ("reference", "Reference (1,200)"),
    ("fresh_same_distribution", "Five new seeds (6,000)"),
    ("rare_anomaly", "Rare anomalies (2,040)"),
    ("shifted_normal", "Shifted normal (1,000)"),
    ("unseen_cold", "Unseen cold (300)"),
]:
    for method, name in [("isolation_forest", "Isolation Forest"), ("threshold", "Threshold 32/80")]:
        m = extended_ai["datasets"][key][method]
        recall = f"{100*m['recall']:.2f}" if m["anomalous"] else "---"
        fpr = f"{100*m['false_positive_rate']:.2f}" if m["normal"] else "---"
        f1 = f"{m['f1']:.4f}" if m["anomalous"] else "---"
        comparison.append(f"{label} & {name} & {100*m['accuracy']:.2f} & {recall} & {fpr} & {f1}" + r" \\ \hline")
comparison.append(r"\end{longtable}")
(report / "ai_evaluation.tex").write_text("\n".join(comparison) + "\n", encoding="utf-8")
grid_table_count = 0
table_pattern = re.compile(r"\\begin\{(longtable|tabular)\}\{([^\n]+)\}(.*?)\\end\{\1\}", re.S)
for source in [report / "main.tex", report / "appendix.tex", report / "ai_evaluation.tex",
               *sorted((report / "chapters").glob("*.tex"))]:
    for match in table_pattern.finditer(source.read_text(encoding="utf-8")):
        kind, columns, body = match.groups()
        column_count = len(re.findall(r"P\{[^{}]+\}|[lcr]", columns))
        if not columns.startswith("|") or not columns.endswith("|") or columns.count("|") != column_count + 1:
            raise SystemExit(f"Table needs closed column borders: {source.name}")
        if any("&" in line and not line.rstrip().endswith(r"\hline") for line in body.splitlines()):
            raise SystemExit(f"Table needs a horizontal border after each row: {source.name}")
        if kind == "longtable" and r"\endhead" not in body:
            raise SystemExit(f"Long table needs a repeated bordered header: {source.name}")
        grid_table_count += 1
subprocess.run([sys.executable, "scripts/make_figures.py"], check=True)
engine = shutil.which("xelatex")
if not engine:
    raise SystemExit("XeLaTeX not found; install MiKTeX or TeX Live")
for iteration in (1, 2):
    run = subprocess.run(
        [
            engine,
            "-interaction=nonstopmode",
            "-halt-on-error",
            "-file-line-error",
            "-output-directory=build",
            "main.tex",
        ],
        cwd=report,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    (ROOT / f"evidence/xelatex_pass{iteration}.log").write_text(run.stdout + run.stderr, encoding="utf-8")
    if run.returncode:
        print(run.stdout[-7000:])
        raise SystemExit(f"XeLaTeX pass {iteration} failed; see evidence log")
filename = f"{meta['course_code']}_{meta['class_code']}_IoTReport.pdf"
destination = report / filename
shutil.copy2(build / "main.pdf", destination)
document = pymupdf.open(destination)
text = re.sub(r"\s+", "", "\n".join(page.get_text() for page in document))
for expected in [meta["instructor"], meta["course_code"], meta["class_code"]] + [
    m[k] for m in meta["members"] for k in ("name", "student_id", "email")
]:
    if re.sub(r"\s+", "", expected) not in text:
        raise SystemExit(f"PDF is missing metadata: {expected}")
for obsolete in ["CHUA_CAP_MA_NHOM", "Chưa được cấp", "GroupCode"]:
    if re.sub(r"\s+", "", obsolete) in text:
        raise SystemExit(f"PDF still contains an obsolete group placeholder: {obsolete}")
log = (build / "main.log").read_text(encoding="utf-8", errors="replace")
issues = [
    line
    for line in log.splitlines()
    if any(
        word in line for word in ("Overfull", "Missing character", "undefined", "ignored error", "Warning:")
    )
]
coreiot_image_files = [
    "SmartRoom_Dashboard.png",
    "Rule_chains_root.png",
    "Rule_chains_SmartRoom_alarms.png",
    "Notification.png",
    "SmartRoom_Dashboard_20261126.png",
]
embedded_sizes = {(item[2], item[3]) for page in document for item in page.get_images()}
coreiot_images = {}
for name in coreiot_image_files:
    path = ROOT / "evidence/coreiot" / name
    if path.exists():
        pixmap = pymupdf.Pixmap(str(path))
        coreiot_images[name] = (pixmap.width, pixmap.height) in embedded_sizes
if not all(coreiot_images.values()):
    raise SystemExit("A supplied CoreIOT screenshot is missing from the compiled PDF")
new_images = {}
for name in ["dashboard_current_desktop.png", "ai_comparison.png", "ai_decision_regions.png"]:
    pixmap = pymupdf.Pixmap(str(ROOT / "evidence" / name))
    new_images[name] = (pixmap.width, pixmap.height) in embedded_sizes
if not all(new_images.values()):
    raise SystemExit("A current switch/AI figure is missing from the compiled PDF")
hardware_images = {}
for name in ["video_hardware_0043.jpg", "video_board_web_0202.jpg",
             "video_cloud_0320.jpg", "video_rulechain_0413.jpg"]:
    pixmap = pymupdf.Pixmap(str(ROOT / "evidence/hardware" / name))
    hardware_images[name] = (pixmap.width, pixmap.height) in embedded_sizes
if not all(hardware_images.values()):
    raise SystemExit("A final-video hardware frame is missing from the PDF")
video_link_embedded = any(meta["video"] == link.get("uri") for page in document for link in page.get_links())
if not video_link_embedded:
    raise SystemExit("The final video link is missing from the PDF hyperlinks")
ai_card_titles = ["AI Availability", "Anomaly Score", "Anomaly Detection", "Inference Time", "Data Source"]
ai_cards_documented = {title: re.sub(r"\s+", "", title) in text for title in ai_card_titles}
if not all(ai_cards_documented.values()):
    raise SystemExit("Updated CoreIOT AI cards are missing from the PDF")
native_spans = [
    span for page in document for block in page.get_text("dict")["blocks"] if "lines" in block
    for line in block["lines"] for span in line["spans"] if span["text"].strip()
]
if any(span["color"] != 0 for span in native_spans):
    raise SystemExit("Report text must be black, including headings and hyperlinks")
plain_text = "\n".join(page.get_text() for page in document)
if plain_text.count(meta["report_date"]) != 1 or meta["report_date"] not in document[0].get_text():
    raise SystemExit("The submission date must appear only on the cover")
(ROOT / "evidence/report_check.json").write_text(
    json.dumps(
        {
            "pages": len(document),
            "latex_issues": issues,
            "metadata_checked": True,
            "source": "report/main.tex",
            "coreiot_images_embedded": coreiot_images,
            "updated_figures_embedded": new_images,
            "hardware_video_frames_embedded": hardware_images,
            "video_link_embedded": video_link_embedded,
            "report_date": meta["report_date"],
            "course_code": meta["course_code"],
            "class_code": meta["class_code"],
            "contributions_percent": {m["name"]: m["contribution_percent"] for m in meta["members"]},
            "repository_maintainer": meta["repository_maintainer"],
            "table_style": "closed cell grid",
            "language": "English",
            "native_text_color": "black",
            "submission_date_on_cover_only": True,
            "grid_tables_checked": grid_table_count,
            "output_file": str(destination.relative_to(ROOT)).replace("\\", "/"),
            "test_count": int(suite.get("tests")),
            "firmware_environment": "standalone",
            "firmware_ram_bytes": int(ram[1]),
            "firmware_flash_bytes": int(flash[1]),
            "ai_model_sha256": extended_ai["model_sha256"],
            "coreiot_ai_cards_documented": ai_cards_documented,
            "latest_coreiot_screenshot_available": "SmartRoom_Dashboard_20261126.png" in coreiot_images,
        },
        indent=2,
    ),
    encoding="utf-8",
)
if issues:
    raise SystemExit("PDF built but layout/references need attention: " + "; ".join(issues))
print(destination)
