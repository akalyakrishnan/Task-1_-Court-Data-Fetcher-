from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

def generate_pdf(case_data, buffer):
    c = canvas.Canvas(buffer, pagesize=A4)
    text = c.beginText(50, 800)
    text.setFont("Helvetica", 12)

    text.textLine("Judgment Summary")
    text.textLine("------------------")
    text.textLine(f"Parties: {case_data.get('parties', 'N/A')}")
    text.textLine(f"Filing Date: {case_data.get('filing_date', 'N/A')}")
    text.textLine(f"Next Hearing: {case_data.get('next_hearing', 'N/A')}")
    text.textLine(f"Case Status: {case_data.get('case_status', 'N/A')}")

    c.drawText(text)
    c.showPage()
    c.save()

