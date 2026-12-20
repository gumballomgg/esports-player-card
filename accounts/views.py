
from django.shortcuts import get_object_or_404, redirect, render
from .models import User
from django.contrib import messages
from django.contrib.auth import login
from .forms import PlayerFilterForm, ProfileForm, RegisterForm
from django.contrib.auth.decorators import login_required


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
    return render(request, "accounts/player_list.html", {"players": players, "form": form})


def player_detail(request, username):
    player = get_object_or_404(User, username=username, is_superuser=False)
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
