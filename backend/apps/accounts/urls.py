from django.urls import path

from .views import LoginView, LogoutView, MeView, RefreshView
from .views import (AuditLogListView, RoleDetailView, RoleListView, SettingsView,
                    UserActiveView, UserDetailView, UserListCreateView)

urlpatterns = [
    path("auth/login/", LoginView.as_view()),
    path("auth/refresh/", RefreshView.as_view()),
    path("auth/logout/", LogoutView.as_view()),
    path("auth/me/", MeView.as_view()),
    
    path("users/", UserListCreateView.as_view()),
    path("users/<int:pk>/", UserDetailView.as_view()),
    path("users/<int:pk>/activate/", UserActiveView.as_view(activate=True)),
    path("users/<int:pk>/deactivate/", UserActiveView.as_view(activate=False)),
    path("roles/", RoleListView.as_view()),
    path("roles/<int:pk>/", RoleDetailView.as_view()),
    path("audit-logs/", AuditLogListView.as_view()),
    path("settings/", SettingsView.as_view()),
]