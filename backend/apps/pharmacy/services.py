from .models import Medicine


def active_medicine_ids(ids):
    return set(Medicine.objects.filter(pk__in=ids, is_active=True).values_list("id", flat=True))