from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="apply"),
    path("challenges/<slug:slug>/", views.challenge_detail, name="challenge_detail"),
    path("received/<uuid:reference>/", views.received, name="application_received"),
    path("status/", views.status_lookup, name="status_lookup"),
    path("organizer/proposals/<int:application_id>/", views.private_proposal, name="private_proposal"),
]
