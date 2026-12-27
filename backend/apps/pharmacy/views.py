from django.shortcuts import render

# Create your views here.
from rest_framework import generics
from rest_framework.filters import SearchFilter

from .models import Medicine
from .serializers import MedicineSerializer


class MedicineListCreateView(generics.ListCreateAPIView):
    serializer_class = MedicineSerializer
    queryset = Medicine.objects.all()
    filter_backends = [SearchFilter]
    search_fields = ["name", "generic_name"]
    required_permission = {"GET": "pharmacy.view_medicine", "POST": "pharmacy.add_medicine"}


class MedicineDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = MedicineSerializer
    queryset = Medicine.objects.all()
    http_method_names = ["get", "patch"]
    required_permission = {"GET": "pharmacy.view_medicine", "PATCH": "pharmacy.change_medicine"}