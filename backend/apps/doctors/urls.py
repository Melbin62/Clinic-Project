from django.urls import path

from .views import (DepartmentDetailView, DepartmentListCreateView, DoctorDetailView,
                    DoctorListCreateView, LeaveDetailView, LeaveListCreateView,
                    ScheduleDetailView, ScheduleListCreateView, MyDoctorProfileView)

urlpatterns = [
    path("departments/", DepartmentListCreateView.as_view()),
    path("departments/<int:pk>/", DepartmentDetailView.as_view()),
    path("doctors/", DoctorListCreateView.as_view()),
    path("doctors/<int:pk>/", DoctorDetailView.as_view()),
    path("doctors/<int:doctor_id>/schedules/", ScheduleListCreateView.as_view()),
    path("schedules/<int:pk>/", ScheduleDetailView.as_view()),
    path("doctors/<int:doctor_id>/leaves/", LeaveListCreateView.as_view()),
    path("leaves/<int:pk>/", LeaveDetailView.as_view()),
    path("doctors/me/", MyDoctorProfileView.as_view()),
]