from django.contrib import admin
from django.urls import include, path

from api.views import react_app

urlpatterns = [
    path("", react_app, name="react-app"),
    path("admin/", admin.site.urls),
    path("api/", include("api.urls")),
]
