from io import BytesIO

from django.utils import timezone
from reportlab.lib.pagesizes import A5
from reportlab.pdfgen import canvas


def build_receipt(bill):
    buffer = BytesIO()
    width, height = A5
    pdf = canvas.Canvas(buffer, pagesize=A5)
    y = height - 40

    def line(left, right="", bold=False):
        nonlocal y
        if y < 40:
            pdf.showPage()
            y = height - 40
        pdf.setFont("Helvetica-Bold" if bold else "Helvetica", 10)
        pdf.drawString(30, y, left[:60])
        pdf.drawRightString(width - 30, y, right)
        y -= 16

    line("Clinic Receipt", bold=True)
    line(f"Bill: {bill.bill_number}", timezone.localtime(bill.created_at).strftime("%d-%m-%Y"))
    line(f"Patient: {bill.patient.first_name} {bill.patient.last_name} ({bill.patient.patient_code})")
    y -= 8
    for item in bill.items.all():
        line(f"{item.description} x {item.quantity}", f"Rs. {item.amount:.2f}")
    y -= 8
    line("Subtotal", f"Rs. {bill.subtotal:.2f}")
    line("Discount", f"Rs. {bill.discount:.2f}")
    line("Tax", f"Rs. {bill.tax:.2f}")
    line("Total", f"Rs. {bill.total:.2f}", bold=True)
    line("Paid (after refunds)", f"Rs. {bill.paid_amount:.2f}")
    line("Balance", f"Rs. {bill.total - bill.paid_amount:.2f}", bold=True)
    pdf.save()
    return buffer.getvalue()