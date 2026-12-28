from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    path("players/", views.player_list, name="player_list"),
    path("players/<str:username>/", views.player_detail, name="player_detail"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="accounts/login.html", redirect_authenticated_user=True,), name="login",),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
    path("account/delete/", views.account_delete, name="account_delete"),
    path("moderation/", views.moderation_panel, name="moderation_panel"),
    path("moderation/<int:user_id>/update/", views.moderation_update, name="moderation_update"),
    path("me/invitations/", views.my_applications, name="my_applications"),
    path("me/notifications/", views.my_notifications, name="my_notifications"),
]