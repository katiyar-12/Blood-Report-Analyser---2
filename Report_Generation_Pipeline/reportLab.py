
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
    KeepTogether,
    LongTable
)
from xml.sax.saxutils import escape


# --------------------------------------------------
# COLOR PALETTE
# --------------------------------------------------

NAVY = colors.HexColor("#17365D")
BLUE = colors.HexColor("#2878B5")
LIGHT_BLUE = colors.HexColor("#EAF3FA")
DARK = colors.HexColor("#263445")
GREY = colors.HexColor("#687789")
LIGHT_GREY = colors.HexColor("#F3F6F9")
RED = colors.HexColor("#C0392B")
LIGHT_RED = colors.HexColor("#FCEDEC")
GREEN = colors.HexColor("#27835B")
LIGHT_GREEN = colors.HexColor("#EAF6EF")
WHITE = colors.white


# --------------------------------------------------
# STYLES
# --------------------------------------------------

styles = getSampleStyleSheet()

styles.add(ParagraphStyle(
    name="ReportTitle",
    parent=styles["Title"],
    fontName="Helvetica-Bold",
    fontSize=23,
    leading=29,
    textColor=NAVY,
    alignment=TA_LEFT,
    spaceAfter=8
))

styles.add(ParagraphStyle(
    name="Subtitle",
    parent=styles["Normal"],
    fontSize=9,
    leading=14,
    textColor=GREY,
    spaceAfter=12
))

styles.add(ParagraphStyle(
    name="SectionHeading",
    parent=styles["Heading2"],
    fontName="Helvetica-Bold",
    fontSize=14,
    leading=19,
    textColor=NAVY,
    spaceBefore=13,
    spaceAfter=9
))

styles.add(ParagraphStyle(
    name="BodyTextCustom",
    parent=styles["BodyText"],
    fontSize=9,
    leading=15,
    textColor=DARK,
    spaceAfter=7
))

styles.add(ParagraphStyle(
    name="SmallText",
    parent=styles["Normal"],
    fontSize=8,
    leading=12,
    textColor=GREY
))

styles.add(ParagraphStyle(
    name="TableHeader",
    parent=styles["Normal"],
    fontName="Helvetica-Bold",
    fontSize=8,
    leading=11,
    textColor=WHITE
))

styles.add(ParagraphStyle(
    name="TableContent",
    parent=styles["Normal"],
    fontSize=7.5,
    leading=11,
    textColor=DARK
))

styles.add(ParagraphStyle(
    name="Disclaimer",
    parent=styles["Normal"],
    fontSize=8,
    leading=12,
    textColor=GREY
))


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def safe_text(value):
    if value is None or value == "":
        return "Not provided"

    return escape(str(value))


def make_paragraph(text, style="BodyTextCustom"):
    return Paragraph(safe_text(text), styles[style])


def get_field(obj, field, default=None):
    if obj is None:
        return default

    if isinstance(obj, dict):
        return obj.get(field, default)

    return getattr(obj, field, default)


def section_heading(title):
    return [
        Paragraph(title, styles["SectionHeading"]),
        HRFlowable(
            width="100%",
            thickness=1,
            color=LIGHT_BLUE,
            spaceAfter=9
        )
    ]


# --------------------------------------------------
# PATIENT INFORMATION
# --------------------------------------------------

def patient_information_section(patient):

    fields = [
        ("Patient Name", get_field(patient, "name")),
        ("Age", get_field(patient, "age")),
        ("Gender", get_field(patient, "gender")),
        ("Hospital / Laboratory", get_field(patient, "hospital")),
        ("Doctor", get_field(patient, "doctor")),
        ("Report Date", get_field(patient, "report_date"))
    ]

    data = []

    for i in range(0, len(fields), 2):

        left = fields[i]
        right = fields[i + 1]

        data.append([
            Paragraph(
                f"<b>{escape(left[0])}</b><br/>{safe_text(left[1])}",
                styles["TableContent"]
            ),
            Paragraph(
                f"<b>{escape(right[0])}</b><br/>{safe_text(right[1])}",
                styles["TableContent"]
            )
        ])

    table = Table(
        data,
        colWidths=[85 * mm, 85 * mm]
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_GREY),
        ("BOX", (0, 0), (-1, -1), 0.5, LIGHT_BLUE),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, WHITE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9)
    ]))

    return table


# --------------------------------------------------
# FINDINGS TABLE
# --------------------------------------------------

def findings_table(findings):

    if not findings:
        return make_paragraph("No findings available.")

    data = [[
        Paragraph("TEST", styles["TableHeader"]),
        Paragraph("VALUE", styles["TableHeader"]),
        Paragraph("REFERENCE RANGE", styles["TableHeader"]),
        Paragraph("STATUS", styles["TableHeader"]),
        Paragraph("EXPLANATION", styles["TableHeader"])
    ]]

    for finding in findings:

        data.append([
            make_paragraph(
                get_field(finding, "test_name")
            ),
            make_paragraph(
                f"{get_field(finding, 'observed_value', '')} "
                f"{get_field(finding, 'unit', '') or ''}"
            ),
            make_paragraph(
                get_field(finding, "reference_range", "Not provided")
            ),
            make_paragraph(
                get_field(finding, "status", "Not specified")
            ),
            make_paragraph(
                get_field(finding, "explanation", "")
            )
        ])

    table = LongTable(
        data,
        colWidths=[
            29 * mm,
            23 * mm,
            29 * mm,
            23 * mm,
            66 * mm
        ],
        repeatRows=1,
        splitByRow=1
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [WHITE, LIGHT_GREY]),
        ("GRID", (0, 0), (-1, -1), 0.4, LIGHT_BLUE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
    ]))

    return table


# --------------------------------------------------
# LIST SECTION
# --------------------------------------------------

def list_section(items):

    if not items:
        return [make_paragraph("No information available.")]

    elements = []

    for item in items:

        if isinstance(item, str):
            text = item

        else:
            food = get_field(item, "food")
            nutrient = get_field(item, "relevant_nutrient")
            reason = get_field(item, "reason")

            if food is not None:
                text = (
                    f"<b>{escape(str(food))}</b><br/>"
                    f"Nutrient: {safe_text(nutrient)}<br/>"
                    f"{safe_text(reason)}"
                )
            else:
                text = str(item)

        elements.append(
            Paragraph(
                f"&bull;&nbsp; {text}",
                styles["BodyTextCustom"]
            )
        )

    return elements


# --------------------------------------------------
# HEADER AND FOOTER
# --------------------------------------------------

def page_decor(canvas, doc):

    canvas.saveState()

    width, height = A4

    # Top header line
    canvas.setStrokeColor(BLUE)
    canvas.setLineWidth(2)
    canvas.line(
        20 * mm,
        height - 15 * mm,
        width - 20 * mm,
        height - 15 * mm
    )

    # Header text
    canvas.setFont("Helvetica-Bold", 8)
    canvas.setFillColor(NAVY)
    canvas.drawString(
        20 * mm,
        height - 12 * mm,
        "BLOOD REPORT ANALYZER"
    )

    # Footer line
    canvas.setStrokeColor(LIGHT_BLUE)
    canvas.setLineWidth(0.7)
    canvas.line(
        20 * mm,
        15 * mm,
        width - 20 * mm,
        15 * mm
    )

    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(GREY)

    canvas.drawString(
        20 * mm,
        10 * mm,
        "AI-generated informational report | Not a medical diagnosis"
    )

    canvas.drawRightString(
        width - 20 * mm,
        10 * mm,
        f"Page {doc.page}"
    )

    canvas.restoreState()


# --------------------------------------------------
# MAIN PDF GENERATOR
# --------------------------------------------------

def generate_pdf(report, output_path="blood_report.pdf"):

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=23 * mm,
        bottomMargin=22 * mm,
        title="Blood Report Analysis",
        author="Blood Report Analyzer"
    )

    story = []

    # Title
    story.append(Spacer(1, 5 * mm))

    story.append(
        Paragraph(
            "Blood Report<br/>Analysis",
            styles["ReportTitle"]
        )
    )

    story.append(
        Paragraph(
            "Comprehensive laboratory findings and informational analysis",
            styles["Subtitle"]
        )
    )

    story.append(Spacer(1, 4 * mm))

    # Patient information
    story.extend(section_heading("01. Patient Information"))

    story.append(
        patient_information_section(
            get_field(report, "patient_information")
        )
    )

    # Executive summary
    story.extend(section_heading("02. Executive Summary"))

    story.append(
        make_paragraph(
            get_field(report, "executive_summary", "")
        )
    )

    # Critical findings
    critical = get_field(report, "critical_findings", [])

    story.extend(section_heading("03. Critical Findings"))

    if critical:
        story.append(
            Paragraph(
                "Findings requiring attention according to the supplied "
                "classification. This label does not independently establish "
                "a medical emergency.",
                styles["SmallText"]
            )
        )
        story.append(Spacer(1, 5))
        story.append(findings_table(critical))
    else:
        story.append(
            make_paragraph("No critical findings were supplied.")
        )

    # Abnormal findings
    story.extend(section_heading("04. Other Abnormal Findings"))

    story.append(
        findings_table(
            get_field(report, "abnormal_findings", [])
        )
    )

    # Normal findings
    story.extend(section_heading("05. Normal Findings"))

    story.append(
        findings_table(
            get_field(report, "normal_findings", [])
        )
    )

    # Possible causes
    story.extend(section_heading("06. Possible Explanations"))

    story.extend(
        list_section(
            get_field(report, "possible_causes", [])
        )
    )

    # Dietary recommendations
    story.extend(section_heading("07. Dietary Recommendations"))

    story.extend(
        list_section(
            get_field(report, "dietary_recommendations", [])
        )
    )

    # Conclusion
    story.extend(section_heading("08. Conclusion"))

    story.append(
        make_paragraph(
            get_field(report, "conclusion", "")
        )
    )

    # Disclaimer
    story.extend(section_heading("09. Medical Disclaimer"))

    disclaimer = get_field(report, "medical_disclaimer", "")

    disclaimer_box = Table(
        [[make_paragraph(disclaimer, "Disclaimer")]],
        colWidths=[170 * mm]
    )

    disclaimer_box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BLUE),
        ("BOX", (0, 0), (-1, -1), 0.7, BLUE),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10)
    ]))

    story.append(disclaimer_box)

    # Generate PDF
    doc.build(
        story,
        onFirstPage=page_decor,
        onLaterPages=page_decor
    )

    return output_path
