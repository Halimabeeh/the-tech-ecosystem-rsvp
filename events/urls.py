from django.urls import path
from . import views
urlpatterns = [
    path("", views.home, name="home"),
    path("organizer/", views.organizer_dashboard, name="organizer_dashboard"),
    path("organizer/events/<int:event_id>/content/", views.organizer_event_content, name="organizer_event_content"),
    path("organizer/events/<int:event_id>/content/new/<str:kind>/", views.organizer_content_add, name="organizer_content_add"),
    path("organizer/content/<int:content_id>/edit/", views.organizer_content_edit, name="organizer_content_edit"),
    path("organizer/content/<int:content_id>/delete/", views.organizer_content_delete, name="organizer_content_delete"),
    path("media/event-content/<str:filename>", views.event_content_image, name="event_content_image"),
    path("events/<slug:slug>/", views.event_detail, name="event_detail"),
    path("events/<slug:slug>/register/", views.register, name="register"),
    path("events/<slug:slug>/complete/<uuid:code>/", views.registration_complete, name="registration_complete"),
]
