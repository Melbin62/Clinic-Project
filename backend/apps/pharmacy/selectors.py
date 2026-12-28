from datetime import timedelta

from django.db.models import F, Q, Sum
from django.db.models.functions import Coalesce
from django.utils import timezone

from .models import Medicine, MedicineBatch


def stock_levels():
    usable = Q(batches__expiry_date__gte=timezone.localdate())
    return (Medicine.objects.filter(is_active=True)
            .annotate(stock=Coalesce(Sum("batches__quantity_in_stock", filter=usable), 0))
            .order_by("name"))


def low_stock():
    return stock_levels().filter(stock__lt=F("reorder_level"))


def expiring(days):
    limit = timezone.localdate() + timedelta(days=days)
    return MedicineBatch.objects.filter(
        quantity_in_stock__gt=0, expiry_date__lte=limit).select_related("medicine")