from django.urls import include, path

urlpatterns = [
    path("", include("supdesk_app.urls")),
]
