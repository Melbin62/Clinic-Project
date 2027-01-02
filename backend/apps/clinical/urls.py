from django.urls import path

from . import views as v
from . import me_views as me

urlpatterns = [
    path("appointments/<int:pk>/vitals/", v.VitalsView.as_view()),
    path("vitals/<int:pk>/", v.VitalsDetailView.as_view()),
    path("appointments/<int:pk>/consultation/", v.ConsultationView.as_view()),
    path("consultations/<int:pk>/", v.ConsultationDetailView.as_view()),
    path("consultations/<int:pk>/prescription/", v.PrescriptionCreateView.as_view()),
    path("prescriptions/<int:pk>/", v.PrescriptionDetailView.as_view()),
    path("patients/<int:patient_id>/consultations/", v.PatientConsultationsView.as_view()),
    path("patients/<int:patient_id>/prescriptions/", v.PatientPrescriptionsView.as_view()),
    path("patients/<int:patient_id>/documents/", v.DocumentListCreateView.as_view()),
    path("documents/<int:pk>/", v.DocumentDetailView.as_view()),
    
    path("me/visits/", me.MyVisitsView.as_view()),
    path("me/prescriptions/", me.MyPrescriptionsView.as_view()),
    path("me/documents/", me.MyDocumentsView.as_view()),
    path("me/documents/<int:pk>/", me.MyDocumentDownloadView.as_view()),
]