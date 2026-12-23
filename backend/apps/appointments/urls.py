from django.urls import path

from .views import SlotBlockView, SlotGenerateView, SlotListView

urlpatterns = [
    path("slots/", SlotListView.as_view()),
    path("slots/generate/", SlotGenerateView.as_view()),
    path("slots/<int:pk>/block/", SlotBlockView.as_view()),
]