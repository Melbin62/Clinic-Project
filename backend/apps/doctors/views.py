from django.shortcuts import render

# Create your views here.
from rest_framework import generics

from core.audit import log_action
from core.permissions import ReadAuthenticatedWritePermission

from .models import Department, Doctor
from .serializers import DepartmentSerializer, DoctorSerializer


class DepartmentListCreateView(generics.ListCreateAPIView):
    serializer_class = DepartmentSerializer
    permission_classes = [ReadAuthenticatedWritePermission]
    required_permission = {"POST": "doctors.add_department"}

    def get_queryset(self):
        qs = Department.objects.all()
        if self.request.user.has_perm("doctors.change_department"):
            return qs
        return qs.filter(is_active=True)


class DepartmentDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = DepartmentSerializer
    queryset = Department.objects.all()
    http_method_names = ["get", "patch"]
    permission_classes = [ReadAuthenticatedWritePermission]
    required_permission = {"PATCH": "doctors.change_department"}


class DoctorListCreateView(generics.ListCreateAPIView):
    serializer_class = DoctorSerializer
    permission_classes = [ReadAuthenticatedWritePermission]
    required_permission = {"POST": "doctors.add_doctor"}

    def get_queryset(self):
        qs = Doctor.objects.select_related("user", "department")
        if not self.request.user.has_perm("doctors.change_doctor"):
            qs = qs.filter(is_available=True, user__is_active=True)
        department = self.request.query_params.get("department")
        return qs.filter(department_id=department) if department else qs

    def perform_create(self, serializer):
        doctor = serializer.save()
        log_action(self.request, "create", "doctor", doctor.id)


class DoctorDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = DoctorSerializer
    queryset = Doctor.objects.select_related("user", "department")
    http_method_names = ["get", "patch"]
    permission_classes = [ReadAuthenticatedWritePermission]
    required_permission = {"PATCH": "doctors.change_doctor"}

    def perform_update(self, serializer):
        doctor = serializer.save()
        log_action(self.request, "update", "doctor", doctor.id)