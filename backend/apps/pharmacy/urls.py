# from django.urls import path

# from .views import MedicineDetailView, MedicineListCreateView

# urlpatterns = [
#     path("medicines/", MedicineListCreateView.as_view()),
#     path("medicines/<int:pk>/", MedicineDetailView.as_view()),
# ]

from django.urls import path

from . import views as v

urlpatterns = [
    path("medicines/", v.MedicineListCreateView.as_view()),
    path("medicines/<int:pk>/", v.MedicineDetailView.as_view()),
    path("medicines/<int:pk>/batches/", v.BatchListCreateView.as_view()),
    path("pharmacy/stock/", v.StockView.as_view()),
    path("pharmacy/low-stock/", v.LowStockView.as_view()),
    path("pharmacy/expiring/", v.ExpiringView.as_view()),
    path("pharmacy/stock/adjust/", v.AdjustView.as_view()),
    path("pharmacy/stock-movements/", v.MovementListView.as_view()),
    path("pharmacy/prescriptions/", v.QueueView.as_view()),
    path("pharmacy/prescriptions/<int:pk>/dispense/", v.DispenseView.as_view()),
    path("suppliers/", v.SupplierListCreateView.as_view()),
    path("suppliers/<int:pk>/", v.SupplierDetailView.as_view()),
    path("purchases/", v.PurchaseListCreateView.as_view()),
    path("purchases/<int:pk>/", v.PurchaseDetailView.as_view()),
    path("purchases/<int:pk>/receive/", v.ReceiveView.as_view()),
]