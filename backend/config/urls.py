from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("apps.accounts.urls")),
    path("api/", include("apps.patients.urls")),
    path("api/", include("apps.doctors.urls")),
    path("api/", include("apps.appointments.urls")),
    path("api/", include("apps.clinical.urls")),
    path("api/", include("apps.pharmacy.urls")),
    path("api/", include("apps.billing.urls")),
]