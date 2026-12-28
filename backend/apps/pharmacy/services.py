from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.billing import services as billing
from core.exceptions import Conflict

from .models import Medicine, MedicineBatch, Purchase, PurchaseItem, StockMovement


def active_medicine_ids(ids):
    return set(Medicine.objects.filter(pk__in=ids, is_active=True).values_list("id", flat=True))


def _change_stock(batch, quantity, movement_type, reference_type, reference_id, user):
    """The only place where stock changes. The batch row must be locked or new."""
    if batch.quantity_in_stock + quantity < 0:
        raise Conflict("Stock cannot go below zero.")
    batch.quantity_in_stock += quantity
    batch.save(update_fields=["quantity_in_stock", "updated_at"])
    StockMovement.objects.create(
        batch=batch, movement_type=movement_type, quantity=quantity,
        reference_type=reference_type, reference_id=reference_id, performed_by=user)


@transaction.atomic
def add_batch(medicine, user, quantity, **data):
    """Opening stock."""
    try:
        with transaction.atomic():
            batch = MedicineBatch.objects.create(medicine=medicine, **data)
    except IntegrityError:
        raise Conflict("This batch number already exists for the medicine.")
    _change_stock(batch, quantity, "adjustment", "adjustment", None, user)
    return batch


@transaction.atomic
def adjust_stock(user, batch_id, quantity, movement_type):
    batch = MedicineBatch.objects.select_for_update().filter(pk=batch_id).first()
    if batch is None:
        raise ValidationError({"batch": ["Batch not found."]})
    _change_stock(batch, quantity, movement_type, "adjustment", None, user)
    return batch


@transaction.atomic
def create_purchase(items, **data):
    total = sum(i["quantity"] * i["unit_cost"] for i in items)
    purchase = Purchase.objects.create(total_amount=total, **data)
    PurchaseItem.objects.bulk_create([PurchaseItem(purchase=purchase, **i) for i in items])
    return purchase


@transaction.atomic
def receive_purchase(purchase_id, user):
    purchase = Purchase.objects.select_for_update().get(pk=purchase_id)
    if purchase.status == "received":
        raise Conflict("This purchase was already received.")
    for item in purchase.items.order_by("medicine_id", "batch_number"):
        batch, _ = MedicineBatch.objects.select_for_update().get_or_create(
            medicine_id=item.medicine_id, batch_number=item.batch_number,
            defaults={"expiry_date": item.expiry_date, "purchase_price": item.unit_cost})
        if batch.expiry_date != item.expiry_date:
            raise Conflict(f"Batch {item.batch_number} exists with another expiry date.")
        _change_stock(batch, item.quantity, "purchase", "purchase", purchase.id, user)
    purchase.status = "received"
    purchase.save(update_fields=["status", "updated_at"])
    return purchase


@transaction.atomic
def dispense(prescription_id, requested, user):
    """requested: list of {"item": id, "quantity": n}. All succeed or none do."""
    from apps.clinical import services as clinical

    prescription = clinical.lock_for_dispensing(prescription_id)
    items = {i.id: i for i in prescription.items.select_related("medicine")}
    wanted = {}
    for row in requested:
        item = items.get(row["item"])
        if item is None or item in wanted:
            raise ValidationError({"items": ["Unknown or repeated item."]})
        if row["quantity"] > item.quantity - item.quantity_dispensed:
            raise ValidationError({"items": [f"{item.medicine}: more than the remaining quantity."]})
        wanted[item] = row["quantity"]

    today = timezone.localdate()
    lines = []
    for item, quantity in sorted(wanted.items(), key=lambda pair: pair[0].medicine_id):
        batches = list(MedicineBatch.objects.select_for_update().filter(
            medicine_id=item.medicine_id, expiry_date__gte=today, quantity_in_stock__gt=0
        ).order_by("expiry_date", "id"))  # earliest expiry first
        if sum(b.quantity_in_stock for b in batches) < quantity:
            raise Conflict(f"Not enough stock for {item.medicine}.")
        left = quantity
        for batch in batches:
            take = min(left, batch.quantity_in_stock)
            if take:
                _change_stock(batch, -take, "dispense", "prescription", prescription.id, user)
                left -= take
        lines.append({"description": str(item.medicine), "quantity": quantity,
                      "unit_price": item.medicine.unit_price, "prescription_item": item})

    clinical.record_dispensed(prescription, wanted)
    appointment = prescription.consultation.appointment
    return billing.add_pharmacy_lines(
        appointment.patient_id, appointment.id, prescription, lines, user)