from django.urls import path

from .views import PatientDetailView, PatientListCreateView

urlpatterns = [
    path("patients/", PatientListCreateView.as_view()),
    path("patients/<int:pk>/", PatientDetailView.as_view()),
]