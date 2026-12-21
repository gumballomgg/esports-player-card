from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User

class RegisterForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username",)


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = (
            "description",
            "avatar_url",
            "game",
            "role",
            "region",
            "language",
        )
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }

class PlayerFilterForm(forms.Form):
    q = forms.CharField(label="Поиск по имени", required=False, max_length=50)
    only_organizers = forms.BooleanField(label="Только организаторы", required=False)

    game = forms.ChoiceField(
        label="Игра",
        choices=[("", "Все игры")] + User.GAME_CHOICES,
        required=False
    )
    role = forms.ChoiceField(
        label="Роль",
        choices=[("", "Все роли")] + User.ROLE_CHOICES,
        required=False
    )
    region = forms.ChoiceField(
        label="Регион",
        choices=[("", "Все регионы")] + User.REGION_CHOICES,
        required=False
    )
    language = forms.ChoiceField(
        label="Язык",
        choices=[("", "Все языки")] + User.LANGUAGE_CHOICES,
        required=False
    )
class ModerationUserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("is_active", "is_organizer")