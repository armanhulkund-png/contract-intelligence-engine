
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from app.services.report_schema import ContractReport


class PDFReportService:

    def __init__(self):
        self.styles = getSampleStyleSheet()

        self.styles.add(
            ParagraphStyle(
                name="ReportTitle",
                parent=self.styles["Title"],
                fontSize=20,
                leading=25,
                alignment=TA_CENTER,
                textColor=colors.HexColor("#17365D"),
                spaceAfter=12,
            )
        )

        self.styles.add(
            ParagraphStyle(
                name="SectionHeading",
                parent=self.styles["Heading2"],
                fontSize=13,
                leading=17,
                textColor=colors.HexColor("#17365D"),
                spaceBefore=14,
                spaceAfter=7,
            )
        )

        self.styles.add(
            ParagraphStyle(
                name="ReportBody",
                parent=self.styles["BodyText"],
                fontSize=9,
                leading=13,
                spaceAfter=5,
            )
        )

    def _paragraph(self, value):
        safe_text = escape(str(value)).replace("\n", "<br/>")
        return Paragraph(safe_text, self.styles["ReportBody"])

    def _add_section(self, story, heading, items):
        story.append(
            Paragraph(escape(heading), self.styles["SectionHeading"])
        )

        if not items:
            story.append(self._paragraph("No information available."))
            return

        for item in items:
            story.append(
                Paragraph(
                    "&#8226; " + escape(str(item)),
                    self.styles["ReportBody"],
                )
            )

    def _add_risks(self, story, risks):
        story.append(
            Paragraph("Risk Findings", self.styles["SectionHeading"])
        )

        if not risks:
            story.append(self._paragraph("No risks identified."))
            return

        rows = [
            [
                self._paragraph("Risk"),
                self._paragraph("Severity"),
                self._paragraph("Description"),
                self._paragraph("Source Clause"),
            ]
        ]

        for risk in risks:
            rows.append(
                [
                    self._paragraph(risk["risk_title"]),
                    self._paragraph(risk["risk_level"].upper()),
                    self._paragraph(risk["description"]),
                    self._paragraph(risk["source_clause"]),
                ]
            )

        table = Table(
            rows,
            colWidths=[32 * mm, 20 * mm, 58 * mm, 58 * mm],
            repeatRows=1,
        )

        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0),
                     colors.HexColor("#17365D")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 5),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )

        story.append(table)

    def _add_obligations(self, story, obligations):
        story.append(
            Paragraph("Obligations and Deadlines",
                      self.styles["SectionHeading"])
        )

        if not obligations:
            story.append(self._paragraph("No obligations identified."))
            return

        rows = [
            [
                self._paragraph("Description"),
                self._paragraph("Responsible Party"),
                self._paragraph("Due Date"),
                self._paragraph("Risk"),
            ]
        ]

        for item in obligations:
            rows.append(
                [
                    self._paragraph(item["description"]),
                    self._paragraph(item["responsible_party"]),
                    self._paragraph(item.get("due_date") or "Not specified"),
                    self._paragraph(item["risk_level"].upper()),
                ]
            )

        table = Table(
            rows,
            colWidths=[65 * mm, 45 * mm, 30 * mm, 28 * mm],
            repeatRows=1,
        )

        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0),
                     colors.HexColor("#17365D")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 5),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )

        story.append(table)

    def _add_page_number(self, canvas, document):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)

        canvas.drawString(
            20 * mm,
            12 * mm,
            "Contract Intelligence Engine",
        )

        canvas.drawRightString(
            190 * mm,
            12 * mm,
            f"Page {document.page}",
        )

        canvas.restoreState()

    def generate_pdf(
        self,
        report_data: dict,
        output_path: str = "reports/contract_report.pdf",
    ) -> str:

        validated_report = ContractReport.model_validate(report_data)
        report = validated_report.model_dump(mode="json")

        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        document = SimpleDocTemplate(
            str(output_file),
            pagesize=A4,
            rightMargin=20 * mm,
            leftMargin=20 * mm,
            topMargin=20 * mm,
            bottomMargin=22 * mm,
            title="Contract Intelligence Report",
            author="Contract Intelligence Engine",
        )

        story = []

        story.append(
            Paragraph("CONTRACT INTELLIGENCE REPORT",
                      self.styles["ReportTitle"])
        )

        info = report["contract_info"]

        story.append(
            self._paragraph(f"Contract: {info['contract_name']}")
        )
        story.append(
            self._paragraph(f"Type: {info['contract_type']}")
        )
        story.append(
            self._paragraph(f"Party A: {info['party_a']}")
        )
        story.append(
            self._paragraph(f"Party B: {info['party_b']}")
        )
        story.append(
            self._paragraph(f"AI Provider: {report['ai_provider']}")
        )

        story.append(Spacer(1, 10))

        story.append(
            Paragraph("Executive Summary",
                      self.styles["SectionHeading"])
        )
        story.append(self._paragraph(report["executive_summary"]))

        self._add_section(
            story, "Key Clauses", report["key_clauses"]
        )

        self._add_risks(story, report["risks"])

        self._add_section(
            story, "Missing Information", report["missing_clauses"]
        )

        self._add_section(
            story, "Recommendations", report["recommendations"]
        )

        self._add_obligations(story, report["obligations"])

        document.build(
            story,
            onFirstPage=self._add_page_number,
            onLaterPages=self._add_page_number,
        )

        return str(output_file)


pdf_report_service = PDFReportService()
