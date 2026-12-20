"""
URL configuration for config project.

Django идёт по списку urlpatterns сверху вниз и берёт первый подходящий адрес.
"""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("accounts.urls")),
    path("", include("web.urls")),
]
