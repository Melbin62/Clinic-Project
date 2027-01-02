from django.urls import path

from .views import (AppointmentDetailView, AppointmentListCreateView, CancelView, CheckInView,
                    CompleteView, ConfirmView, NoShowView, QueueView, RescheduleView,
                    SlotBlockView, SlotGenerateView, SlotListView, StartView, WalkInView)

from . import me_views as me


urlpatterns = [
    path("slots/", SlotListView.as_view()),
    path("slots/generate/", SlotGenerateView.as_view()),
    path("slots/<int:pk>/block/", SlotBlockView.as_view()),
    path("appointments/", AppointmentListCreateView.as_view()),
    path("appointments/queue/", QueueView.as_view()),
    path("appointments/walk-in/", WalkInView.as_view()),
    path("appointments/<int:pk>/", AppointmentDetailView.as_view()),
    path("appointments/<int:pk>/reschedule/", RescheduleView.as_view()),
    path("appointments/<int:pk>/cancel/", CancelView.as_view()),
    path("appointments/<int:pk>/confirm/", ConfirmView.as_view()),
    path("appointments/<int:pk>/check-in/", CheckInView.as_view()),
    path("appointments/<int:pk>/start/", StartView.as_view()),
    path("appointments/<int:pk>/complete/", CompleteView.as_view()),
    path("appointments/<int:pk>/no-show/", NoShowView.as_view()),
    
    path("me/appointments/", me.MyAppointmentsView.as_view()),
    path("me/appointments/<int:pk>/cancel/", me.MyCancelView.as_view()),
    path("me/appointments/<int:pk>/reschedule/", me.MyRescheduleView.as_view()),
]