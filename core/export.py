import csv
import os
from datetime import datetime
from typing import List
from models.task import Task
from config import EXPORT_DIR


def export_csv(tasks: List[Task]) -> str:
    ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(EXPORT_DIR, "csv", f"tasks_{ts}.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id","title","category","priority",
                                          "done","note","due_date","created_at"])
        w.writeheader()
        for t in tasks:
            w.writerow(t.to_dict())
    return path


def export_pdf(tasks: List[Task]) -> str:
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors as rlc
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
    except ImportError:
        return ""

    ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = os.path.join(EXPORT_DIR, "pdf", f"tasks_{ts}.pdf")

    doc    = SimpleDocTemplate(path, pagesize=A4)
    styles = getSampleStyleSheet()
    elems  = [
        Paragraph("☕ CuteTodo — Task Export", styles["Title"]),
        Spacer(1, 12),
        Paragraph(f"Exported: {datetime.now().strftime('%B %d, %Y %H:%M')}",
                  styles["Normal"]),
        Spacer(1, 20),
    ]

    data = [["#", "Task", "Category", "Priority", "Done", "Due"]]
    for i, t in enumerate(tasks, 1):
        data.append([
            str(i),
            t.title[:50],
            t.category,
            t.priority,
            "✓" if t.done else "○",
            t.due_date or "—",
        ])

    tbl = Table(data, colWidths=[25, 220, 70, 60, 35, 80])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), rlc.HexColor("#8D5A44")),
        ("TEXTCOLOR",  (0,0), (-1,0), rlc.white),
        ("FONTNAME",   (0,0), (-1,0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [rlc.HexColor("#F7EFE5"), rlc.HexColor("#EDE0D4")]),
        ("GRID",       (0,0), (-1,-1), 0.5, rlc.HexColor("#BFA58D")),
        ("FONTSIZE",   (0,0), (-1,-1), 9),
        ("ALIGN",      (4,0), (4,-1), "CENTER"),
    ]))
    elems.append(tbl)
    doc.build(elems)
    return path
