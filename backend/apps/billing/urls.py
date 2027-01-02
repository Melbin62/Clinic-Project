from django.urls import path

from . import views as v
from . import me_views as me

urlpatterns = [
    path("bills/", v.BillListCreateView.as_view()),
    path("bills/<int:pk>/", v.BillDetailView.as_view()),
    path("bills/<int:pk>/cancel/", v.CancelBillView.as_view()),
    path("bills/<int:pk>/payments/", v.PayView.as_view()),
    path("bills/<int:pk>/receipt/", v.ReceiptView.as_view()),
    path("payments/", v.PaymentListView.as_view()),
    path("payments/<int:pk>/refund/", v.RefundView.as_view()),
    path("billing/daily-summary/", v.DailySummaryView.as_view()),
    path("patients/<int:patient_id>/bills/", v.PatientBillsView.as_view()),
    
    path("me/bills/", me.MyBillsView.as_view()),
    path("me/bills/<int:pk>/receipt/", me.MyReceiptView.as_view()),
]