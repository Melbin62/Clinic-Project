from decimal import ROUND_HALF_UP, Decimal

from django.db import IntegrityError, transaction
from django.db.models import Sum
from rest_framework.exceptions import ValidationError

from apps.accounts import services as accounts
from core.exceptions import Conflict

from .models import Bill, BillItem, Payment, Refund


def _recalculate(bill):
    if bill.discount > bill.subtotal:
        raise ValidationError({"discount": ["Discount cannot exceed the subtotal."]})
    rate = Decimal(str(accounts.get_setting("tax_rate", 0)))
    bill.tax = ((bill.subtotal - bill.discount) * rate / 100).quantize(Decimal("0.01"), ROUND_HALF_UP)
    bill.total = bill.subtotal - bill.discount + bill.tax
    if bill.paid_amount >= bill.total:
        bill.status = "paid"
    elif bill.paid_amount > 0:
        bill.status = "partially_paid"
    else:
        bill.status = "pending"


def _add_lines(bill, lines):
    for line in lines:
        amount = line["unit_price"] * line["quantity"]
        BillItem.objects.create(bill=bill, amount=amount, **line)
        bill.subtotal += amount


def _new_bill(**data):
    bill = Bill.objects.create(**data)
    bill.bill_number = f"B{bill.pk:06d}"
    return bill


def _lock(bill_id):
    return Bill.objects.select_for_update().get(pk=bill_id)


@transaction.atomic
def add_pharmacy_lines(patient_id, appointment_id, prescription, lines, user):
    bill = (Bill.objects.select_for_update()
            .filter(appointment_id=appointment_id, bill_type="pharmacy")
            .exclude(status="cancelled").first())
    if bill is None:
        bill = _new_bill(bill_type="pharmacy", patient_id=patient_id, appointment_id=appointment_id,
                         prescription=prescription, created_by=user)
    _add_lines(bill, [{"item_type": "medicine", **line} for line in lines])
    _recalculate(bill)
    bill.save()
    return bill


@transaction.atomic
def create_clinic_bill(appointment, items, include_consultation, discount, user):
    if appointment.status not in ("checked_in", "in_consultation", "completed"):
        raise Conflict("Bill the patient after check-in.")
    lines = list(items)
    if include_consultation:
        lines.insert(0, {
            "item_type": "consultation", "quantity": 1,
            "description": f"Consultation: Dr. {appointment.doctor.user.full_name}",
            "unit_price": appointment.doctor.consultation_fee})
    if not lines:
        raise ValidationError({"items": ["Add at least one item."]})
    try:
        with transaction.atomic():
            bill = _new_bill(bill_type="clinic", patient_id=appointment.patient_id,
                             appointment=appointment, discount=discount, created_by=user)
    except IntegrityError:
        raise Conflict("This appointment already has a clinic bill.")
    _add_lines(bill, lines)
    _recalculate(bill)
    bill.save()
    return bill


@transaction.atomic
def update_bill(bill_id, discount=None, items=None):
    bill = _lock(bill_id)
    if bill.status != "pending" or bill.payments.exists():
        raise Conflict("Only unpaid pending bills can be edited.")
    if items is not None:
        if bill.bill_type != "clinic":
            raise Conflict("Pharmacy bill items cannot be changed.")
        if not items:
            raise ValidationError({"items": ["Add at least one item."]})
        bill.items.all().delete()
        bill.subtotal = Decimal("0")
        _add_lines(bill, items)
    if discount is not None:
        bill.discount = discount
    _recalculate(bill)
    bill.save()
    return bill


@transaction.atomic
def cancel_bill(bill_id):
    bill = _lock(bill_id)
    if bill.bill_type == "pharmacy":
        raise Conflict("Pharmacy bills cannot be cancelled.")
    if bill.status != "pending" or bill.payments.exists():
        raise Conflict("Only unpaid bills can be cancelled.")
    bill.status = "cancelled"
    bill.save(update_fields=["status", "updated_at"])
    return bill


@transaction.atomic
def record_payment(bill_id, user, amount, method, reference_number=""):
    bill = _lock(bill_id)
    if bill.status not in ("pending", "partially_paid"):
        raise Conflict(f"A {bill.status} bill cannot take payments.")
    if amount > bill.total - bill.paid_amount:
        raise ValidationError({"amount": ["This is more than the balance."]})
    payment = Payment.objects.create(
        bill=bill, amount=amount, method=method,
        reference_number=reference_number, received_by=user)
    bill.paid_amount += amount
    bill.status = "paid" if bill.paid_amount >= bill.total else "partially_paid"
    bill.save(update_fields=["paid_amount", "status", "updated_at"])
    return payment


@transaction.atomic
def refund(payment_id, user, amount, reason):
    bill = _lock(Payment.objects.values_list("bill_id", flat=True).get(pk=payment_id))
    payment = Payment.objects.get(pk=payment_id)
    done = payment.refunds.aggregate(s=Sum("amount"))["s"] or 0
    if amount > payment.amount - done:
        raise ValidationError({"amount": ["This is more than can be refunded."]})
    result = Refund.objects.create(payment=payment, amount=amount, reason=reason, approved_by=user)
    bill.paid_amount -= amount
    bill.status = "refunded" if bill.paid_amount == 0 else "partially_refunded"
    bill.save(update_fields=["paid_amount", "status", "updated_at"])
    return result