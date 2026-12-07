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
        fields = ("description", "avatar_url")
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }

class PlayerFilterForm(forms.Form):
    q = forms.CharField(label="Поиск по имени", required=False, max_length=50)
    only_organizers = forms.BooleanField(label="Только организаторы", required=False)