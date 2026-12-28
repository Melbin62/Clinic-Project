from django.db import transaction

from .models import Bill, BillItem


@transaction.atomic
def add_pharmacy_lines(patient_id, appointment_id, prescription, lines, user):
    bill = (Bill.objects.select_for_update()
            .filter(appointment_id=appointment_id, bill_type="pharmacy")
            .exclude(status="cancelled").first())
    if bill is None:
        bill = Bill.objects.create(
            bill_type="pharmacy", patient_id=patient_id, appointment_id=appointment_id,
            prescription=prescription, created_by=user)
        bill.bill_number = f"B{bill.pk:06d}"

    for line in lines:
        amount = line["unit_price"] * line["quantity"]
        BillItem.objects.create(bill=bill, item_type="medicine", amount=amount, **line)
        bill.subtotal += amount

    bill.total = bill.subtotal - bill.discount + bill.tax
    if bill.paid_amount > 0 and bill.paid_amount < bill.total:
        bill.status = "partially_paid"
    bill.save()
    return bill