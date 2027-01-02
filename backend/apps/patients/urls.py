from django.urls import path

from .views import PatientDetailView, PatientListCreateView
from . import me_views as me

urlpatterns = [
    path("patients/", PatientListCreateView.as_view()),
    path("patients/<int:pk>/", PatientDetailView.as_view()),
    
    path("auth/register/", me.RegisterView.as_view()),
    path("me/profile/", me.MyProfileView.as_view()),
    path("patients/<int:pk>/link-account/", me.LinkAccountView.as_view()),
]