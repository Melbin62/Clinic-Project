from django.urls import path

from .views import (DepartmentDetailView, DepartmentListCreateView,
                    DoctorDetailView, DoctorListCreateView)

urlpatterns = [
    path("departments/", DepartmentListCreateView.as_view()),
    path("departments/<int:pk>/", DepartmentDetailView.as_view()),
    path("doctors/", DoctorListCreateView.as_view()),
    path("doctors/<int:pk>/", DoctorDetailView.as_view()),
]