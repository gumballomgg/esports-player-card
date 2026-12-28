from django.shortcuts import get_object_or_404, redirect, render
from .models import User
from django.contrib import messages
from django.contrib.auth import login
from .forms import PlayerFilterForm, ProfileForm, RegisterForm, ModerationUserForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
from web.models import TeamApplication
from web.models import Notification


def player_list(request):
    form = PlayerFilterForm(request.GET)
    players = User.objects.filter(is_superuser=False)

    if form.is_valid():
        q = form.cleaned_data["q"]
        if q:
            players = players.filter(username__icontains=q)

        if form.cleaned_data["only_organizers"]:
            players = players.filter(is_organizer=True)

        game = form.cleaned_data["game"]
        if game:
            players = players.filter(game=game)

        role = form.cleaned_data["role"]
        if role:
            players = players.filter(role=role)

        region = form.cleaned_data["region"]
        if region:
            players = players.filter(region=region)

        language = form.cleaned_data["language"]
        if language:
            players = players.filter(language=language)

    players = players.order_by("username")

    paginator = Paginator(players, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "accounts/player_list.html", {
        "players": page_obj,
        "page_obj": page_obj,
        "form": form,
    })


def player_detail(request, username):
    player = get_object_or_404(User, username=username)
    return render(request, "accounts/player_detail.html", {"player": player})

def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Регистрация прошла успешно. Добро пожаловать!")
            return redirect("accounts:player_detail", username=user.username)
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form})


@login_required
def profile_edit(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Профиль сохранён.")
            return redirect("accounts:player_detail", username=request.user.username)
    else:
        form = ProfileForm(instance=request.user)
    return render(request, "accounts/profile_edit.html", {"form": form})


@login_required
def account_delete(request):
    if request.method == "POST":
        user = request.user
        logout(request)
        user.delete()

        messages.success(request, "Аккаунт успешно удалён.")
        return redirect("web:home")

    return render(request, "accounts/account_delete.html")


@login_required
def moderation_panel(request):
    if not request.user.is_staff:
        messages.error(request, "Доступ разрешён только модераторам.")
        return redirect("web:home")

    users = User.objects.filter(is_superuser=False).order_by("username")

    return render(request, "accounts/moderation_panel.html", {
        "users": users,
    })


@login_required
@require_POST
def moderation_update(request, user_id):
    if not request.user.is_staff:
        messages.error(request, "Доступ разрешён только модераторам.")
        return redirect("web:home")

    player = get_object_or_404(
        User,
        id=user_id,
        is_superuser=False,
        is_staff=False
    )

    form = ModerationUserForm(request.POST, instance=player)

    if form.is_valid():
        form.save()
        messages.success(request, "Данные пользователя обновлены.")

    return redirect("accounts:moderation_panel")

@login_required
def my_applications(request):
    sent_applications = TeamApplication.objects.filter(
        player=request.user
    ).select_related("team").order_by("-created_at")

    received_applications = TeamApplication.objects.filter(
        team__captain=request.user
    ).select_related("team", "player").order_by("-created_at")

    return render(request, "accounts/my_applications.html", {
        "sent_applications": sent_applications,
        "received_applications": received_applications,
    })

@login_required
def my_notifications(request):
    notifications = Notification.objects.filter(
        recipient=request.user
    )

    notifications.filter(is_read=False).update(is_read=True)

    return render(request, "accounts/my_notifications.html", {
        "notifications": notifications,
    })