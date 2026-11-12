from django.urls import path

from . import views

urlpatterns = [
    path("", views.location_list, name="location_list"),
    path("add/", views.location_add, name="location_add"),
    path("<int:pk>/edit/", views.location_edit, name="location_edit"),
]
