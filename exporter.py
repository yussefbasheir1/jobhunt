"""
exporter.py — Export saved jobs to Excel and PDF
"""
import json
from datetime import datetime

def export_excel(jobs):
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Saved Jobs"

    # Header style
    header_fill = PatternFill("solid", fgColor="00f5ff")
    header_font = Font(bold=True, color="080b14")

    headers = ["Title", "Company", "Location", "Score", "Status",
               "Source", "Salary", "URL", "Description", "Posted"]
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    # Data rows
    status_colors = {
        "saved": "ffd700", "applied": "00cc66",
        "interview": "aa88ff", "rejected": "e94560",
        "offer": "ff9944", "new": "00f5ff",
    }

    for row, job in enumerate(jobs, 2):
        status = job.get("status", "saved")
        row_data = [
            job.get("title", ""),
            job.get("company", ""),
            job.get("location", ""),
            f"{job.get('score', 0)}%",
            status,
            job.get("source", ""),
            job.get("salary", ""),
            job.get("url", ""),
            job.get("description", "")[:200],
            job.get("posted", ""),
        ]
        for col, val in enumerate(row_data, 1):
            cell = ws.cell(row=row, column=col, value=val)
            if col == 5:  # Status column
                color = status_colors.get(status, "ffffff")
                cell.fill = PatternFill("solid", fgColor=color)
                cell.font = Font(color="080b14", bold=True)

    # Column widths
    widths = [30, 20, 15, 8, 12, 12, 15, 40, 50, 12]
    for col, width in enumerate(widths, 1):
        ws.column_dimensions[chr(64+col)].width = width

    filename = f"jobs_export_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
    wb.save(filename)
    print(f"Exported to {filename}")
    return filename

def export_pdf(jobs):
    from reportlab.lib.pagesizes import letter
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable

    filename = f"jobs_export_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
    doc = SimpleDocTemplate(filename, pagesize=letter,
        leftMargin=0.75*inch, rightMargin=0.75*inch,
        topMargin=0.75*inch, bottomMargin=0.75*inch)

    C_BG   = colors.HexColor("#080b14")
    C_CYAN = colors.HexColor("#00f5ff")
    C_TEXT = colors.HexColor("#e8eaf0")
    C_DIM  = colors.HexColor("#8892a4")
    C_CARD = colors.HexColor("#111827")

    def on_page(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(C_BG)
        canvas.rect(0, 0, letter[0], letter[1], fill=1, stroke=0)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(C_DIM)
        canvas.drawString(0.75*inch, 0.4*inch, "JobHunt Export")
        canvas.drawRightString(letter[0]-0.75*inch, 0.4*inch,
            f"Page {doc.page} — {datetime.now().strftime('%B %d, %Y')}")
        canvas.restoreState()

    title_style = ParagraphStyle("t", fontName="Helvetica-Bold",
        fontSize=22, textColor=C_CYAN, spaceAfter=6)
    sub_style   = ParagraphStyle("s", fontName="Helvetica",
        fontSize=11, textColor=C_DIM, spaceAfter=16)
    job_title   = ParagraphStyle("jt", fontName="Helvetica-Bold",
        fontSize=13, textColor=C_CYAN, spaceBefore=12, spaceAfter=2)
    body_style  = ParagraphStyle("b", fontName="Helvetica",
        fontSize=10, textColor=C_TEXT, leading=14, spaceAfter=4)
    dim_style   = ParagraphStyle("d", fontName="Helvetica",
        fontSize=9, textColor=C_DIM, spaceAfter=4)

    story = [
        Paragraph("◈ JOBHUNT", title_style),
        Paragraph(f"Saved Jobs Export — {len(jobs)} jobs — {datetime.now().strftime('%B %d, %Y')}", sub_style),
        HRFlowable(width="100%", thickness=0.5, color=C_CYAN),
        Spacer(1, 12),
    ]

    status_colors_rl = {
        "saved": "#ffd700", "applied": "#00cc66",
        "interview": "#aa88ff", "rejected": "#e94560",
        "offer": "#ff9944",
    }

    for job in jobs:
        status = job.get("status", "saved")
        sc = status_colors_rl.get(status, "#8892a4")
        story += [
            Paragraph(job.get("title", ""), job_title),
            Paragraph(
                f"{job.get('company','')} · {job.get('location','')} · "
                f"<font color='{sc}'>{status.upper()}</font> · "
                f"Match: {job.get('score',0)}%",
                dim_style),
            Paragraph(job.get("description","")[:250]+"...", body_style),
            Paragraph(f"URL: {job.get('url','')}", dim_style),
            HRFlowable(width="100%", thickness=0.3,
                      color=colors.HexColor("#1e2d42")),
        ]

    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    print(f"PDF exported to {filename}")
    return filename

if __name__ == "__main__":
    # Test with dummy data
    test_jobs = [{
        "title": "Junior Game Developer", "company": "GameStudio",
        "location": "Remote", "score": 85, "status": "applied",
        "source": "RemoteOK", "salary": "$40k-60k",
        "url": "https://example.com", "description": "Unity developer needed",
        "posted": "2026-03-14",
    }]
    export_excel(test_jobs)
    export_pdf(test_jobs)