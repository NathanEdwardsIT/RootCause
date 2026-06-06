"""Professional PDF report generation using ReportLab."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable,
)

from rootcause.config import REPORTS_DIR
from rootcause.database.session import get_session
from rootcause.database.repositories import ReportRepository


class PDFReportGenerator:
    """Generates professional diagnostic PDF reports."""

    def generate(
        self,
        snapshot: dict[str, Any],
        health: dict[str, Any],
        findings: list[dict] | None = None,
        actions_performed: list[dict] | None = None,
        title: str = "RootCause Diagnostic Report",
    ) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"rootcause_report_{timestamp}.pdf"
        filepath = REPORTS_DIR / filename

        doc = SimpleDocTemplate(
            str(filepath),
            pagesize=letter,
            rightMargin=0.75 * inch,
            leftMargin=0.75 * inch,
            topMargin=0.75 * inch,
            bottomMargin=0.75 * inch,
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "CustomTitle", parent=styles["Title"],
            fontSize=24, textColor=colors.HexColor("#1a1a2e"),
            spaceAfter=6,
        )
        heading_style = ParagraphStyle(
            "CustomHeading", parent=styles["Heading2"],
            fontSize=14, textColor=colors.HexColor("#16213e"),
            spaceBefore=16, spaceAfter=8,
        )
        body_style = ParagraphStyle(
            "CustomBody", parent=styles["Normal"],
            fontSize=10, leading=14, textColor=colors.HexColor("#333333"),
        )

        story = []

        story.append(Paragraph("RootCause", title_style))
        story.append(Paragraph(title, styles["Heading3"]))
        story.append(Paragraph(
            f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
            body_style,
        ))
        story.append(Spacer(1, 0.25 * inch))
        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e0e0e0")))
        story.append(Spacer(1, 0.15 * inch))

        # Health Score
        story.append(Paragraph("System Health Score", heading_style))
        overall = health.get("overall", 0)
        grade = health.get("grade", "Unknown")
        score_color = self._score_color(overall)
        story.append(Paragraph(
            f'<font color="{score_color}"><b>{overall}/100</b> — {grade}</font>',
            body_style,
        ))
        story.append(Spacer(1, 0.1 * inch))

        breakdown = health.get("breakdown", {})
        if breakdown:
            bd_data = [["Category", "Score"]]
            for cat, score in breakdown.items():
                bd_data.append([cat.replace("_", " ").title(), f"{score:.0f}/100"])
            bd_table = Table(bd_data, colWidths=[3 * inch, 1.5 * inch])
            bd_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#16213e")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e0e0e0")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8f9fa")]),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]))
            story.append(bd_table)
        story.append(Spacer(1, 0.2 * inch))

        # System Summary
        story.append(Paragraph("System Summary", heading_style))
        sys_data = snapshot.get("system", {})
        hw_data = snapshot.get("hardware", {}).get("wmi_hardware", {})
        summary_lines = []
        if hw_data.get("manufacturer"):
            summary_lines.append(f"<b>System:</b> {hw_data.get('manufacturer', '')} {hw_data.get('model', '')}")
        if hw_data.get("cpu_name"):
            summary_lines.append(f"<b>CPU:</b> {hw_data['cpu_name']}")
        mem = sys_data.get("memory", {})
        if mem.get("total_gb"):
            summary_lines.append(f"<b>RAM:</b> {mem['total_gb']} GB ({mem.get('used_percent', 0)}% used)")
        os_info = sys_data.get("os", {})
        if os_info.get("release"):
            summary_lines.append(f"<b>OS:</b> Windows {os_info['release']}")
        for line in summary_lines:
            story.append(Paragraph(line, body_style))
        story.append(Spacer(1, 0.2 * inch))

        # Detected Issues
        all_findings = findings or health.get("issues", [])
        if all_findings:
            story.append(Paragraph("Detected Issues", heading_style))
            for i, finding in enumerate(all_findings[:15], 1):
                ftitle = finding.get("title", finding.get("message", "Issue"))
                fdesc = finding.get("description", "")
                sev = finding.get("severity", "info")
                conf = finding.get("confidence", 0)
                story.append(Paragraph(
                    f"<b>{i}. {ftitle}</b> [{sev.upper()}]"
                    + (f" (confidence: {conf:.0%})" if conf else ""),
                    body_style,
                ))
                if fdesc:
                    story.append(Paragraph(fdesc, body_style))
                story.append(Spacer(1, 0.05 * inch))
            story.append(Spacer(1, 0.15 * inch))

        # Recommended Fixes
        resolutions = []
        if all_findings:
            for f in all_findings:
                if f.get("description") and ";" in f.get("description", ""):
                    resolutions.extend(f["description"].split("; "))
        if resolutions:
            story.append(Paragraph("Recommended Fixes", heading_style))
            for i, res in enumerate(resolutions[:10], 1):
                story.append(Paragraph(f"{i}. {res.strip()}", body_style))
            story.append(Spacer(1, 0.15 * inch))

        # Actions Performed
        if actions_performed:
            story.append(Paragraph("Actions Performed", heading_style))
            for action in actions_performed:
                status = "✓" if action.get("success") else "✗"
                story.append(Paragraph(
                    f"{status} {action.get('name', 'Unknown')} — {action.get('status', '')}",
                    body_style,
                ))
            story.append(Spacer(1, 0.15 * inch))

        story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e0e0e0")))
        story.append(Spacer(1, 0.1 * inch))
        story.append(Paragraph(
            "<i>Report generated by RootCause Diagnostic Platform</i>",
            ParagraphStyle("Footer", parent=body_style, fontSize=8, textColor=colors.grey),
        ))

        doc.build(story)

        session = get_session()
        repo = ReportRepository(session)
        repo.save(title, str(filepath), health.get("overall", 0), len(all_findings))

        return str(filepath)

    def _score_color(self, score: float) -> str:
        if score >= 75:
            return "#22c55e"
        elif score >= 50:
            return "#eab308"
        return "#ef4444"
