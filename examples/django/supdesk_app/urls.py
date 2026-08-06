from django.urls import path

from . import views

urlpatterns = [
    path("feedback/", views.feedback_summary),
    path("webhooks/supdesk/", views.webhook),
]
