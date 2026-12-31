from django.db.models import Sum

from .models import Payment, Refund


def daily_summary(day):
    collected = dict(Payment.objects.filter(paid_at__date=day)
                     .values_list("method").annotate(s=Sum("amount")).order_by())
    refunded = dict(Refund.objects.filter(created_at__date=day)
                    .values_list("payment__method").annotate(s=Sum("amount")).order_by())
    methods = {}
    for method in ("cash", "upi", "card"):
        c, r = collected.get(method, 0), refunded.get(method, 0)
        methods[method] = {"collected": f"{c:.2f}", "refunded": f"{r:.2f}", "net": f"{c - r:.2f}"}
    net = sum(collected.values()) - sum(refunded.values())
    return {"date": str(day), "methods": methods, "net_total": f"{net:.2f}"}