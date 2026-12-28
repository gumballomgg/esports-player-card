from django.urls import path
from . import views

app_name = "web"

urlpatterns = [
    path("", views.home, name="home"),
    path("teams/", views.team_list, name="team_list"),
    path("teams/create/", views.team_create, name="team_create"),
    path("teams/<int:team_id>/", views.team_detail, name="team_detail"),
    path("teams/<int:team_id>/apply/", views.team_apply, name="team_apply"),
    path("teams/<int:team_id>/applications/", views.team_applications, name="team_applications"),
    path("applications/<int:application_id>/<str:action>/", views.application_update, name="application_update"),
    path("teams/<int:team_id>/edit/", views.team_edit, name="team_edit"),
    path("teams/<int:team_id>/delete/", views.team_delete, name="team_delete"),
    path("teams/<int:team_id>/members/<int:user_id>/remove/", views.team_remove_member, name="team_remove_member"),
]