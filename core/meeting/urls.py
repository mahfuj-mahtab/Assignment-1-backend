from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MeetingViewSet, ParticipantViewSet,SingleParticipantView,MeetingExports
router = DefaultRouter()
router.register('meetings', MeetingViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('participants/meeting/<int:meeting_id>/',ParticipantViewSet.as_view(),name="participants"),
    path('participants/meeting/<int:meeting_id>/<int:participant_id>/',SingleParticipantView.as_view(),name="single-participants"),
    path('meetings/<int:pk>/export/',MeetingExports.as_view(),name="meeting-export"),

    # path('meetings/<int:pk>/export/', export_ics),
]
