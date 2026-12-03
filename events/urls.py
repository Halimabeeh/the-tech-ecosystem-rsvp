from django.urls import path
from . import views
urlpatterns = [path("", views.home, name="home"), path("organizer/", views.organizer_dashboard, name="organizer_dashboard"), path("events/<slug:slug>/", views.event_detail, name="event_detail"), path("events/<slug:slug>/register/", views.register, name="register"), path("events/<slug:slug>/complete/<uuid:code>/", views.registration_complete, name="registration_complete")]
