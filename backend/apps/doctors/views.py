from django.shortcuts import render

# Create your views here.
from rest_framework import generics

from core.audit import log_action
from core.permissions import ReadAuthenticatedWritePermission

from .models import Department, Doctor, DoctorLeave, DoctorSchedule
from .serializers import DepartmentSerializer, DoctorSerializer, LeaveSerializer, ScheduleSerializer


from rest_framework.response import Response

from . import services
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView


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
        
class ScheduleListCreateView(generics.ListCreateAPIView):
    serializer_class = ScheduleSerializer
    required_permission = {"GET": "doctors.view_doctorschedule", "POST": "doctors.add_doctorschedule"}

    def get_doctor(self):
        return services.assert_can_manage(self.request.user, self.kwargs["doctor_id"])

    def get_queryset(self):
        return DoctorSchedule.objects.filter(doctor=self.get_doctor())

    def get_serializer_context(self):
        return {**super().get_serializer_context(), "doctor": self.get_doctor()}

    def perform_create(self, serializer):
        schedule = serializer.save(doctor=self.get_doctor())
        log_action(self.request, "create", "doctor_schedule", schedule.id)


class ScheduleDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ScheduleSerializer
    queryset = DoctorSchedule.objects.select_related("doctor")
    http_method_names = ["get", "patch", "delete"]
    required_permission = {
        "GET": "doctors.view_doctorschedule",
        "PATCH": "doctors.change_doctorschedule",
        "DELETE": "doctors.delete_doctorschedule",
    }

    def get_object(self):
        obj = super().get_object()
        services.assert_can_manage(self.request.user, obj.doctor_id)
        return obj

    def perform_update(self, serializer):
        serializer.save()
        log_action(self.request, "update", "doctor_schedule", serializer.instance.id)

    def perform_destroy(self, instance):
        log_action(self.request, "delete", "doctor_schedule", instance.id)
        instance.delete()


class LeaveListCreateView(generics.ListCreateAPIView):
    serializer_class = LeaveSerializer
    required_permission = {"GET": "doctors.view_doctorleave", "POST": "doctors.add_doctorleave"}

    def get_doctor(self):
        return services.assert_can_manage(self.request.user, self.kwargs["doctor_id"])

    def get_queryset(self):
        return DoctorLeave.objects.filter(doctor=self.get_doctor())

    def create(self, request, *args, **kwargs):
        doctor = self.get_doctor()
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        leave, blocked, clashes, appointments = services.add_leave(doctor, **serializer.validated_data)
        log_action(request, "create", "doctor_leave", leave.id)
        return Response(
            {"leave": LeaveSerializer(leave).data, "blocked_slots": blocked,
             "clashing_slots": clashes, "clashing_appointments": appointments},
            status=201,
        )


class LeaveDetailView(generics.DestroyAPIView):
    queryset = DoctorLeave.objects.select_related("doctor")
    required_permission = "doctors.delete_doctorleave"

    def get_object(self):
        obj = super().get_object()
        services.assert_can_manage(self.request.user, obj.doctor_id)
        return obj

    def perform_destroy(self, instance):
        log_action(self.request, "delete", "doctor_leave", instance.id)
        services.remove_leave(instance)
        
class MyDoctorProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        doctor = generics.get_object_or_404(
            Doctor.objects.select_related("user", "department"), user=request.user)
        return Response(DoctorSerializer(doctor).data)