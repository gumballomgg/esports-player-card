from django.test import TestCase
from django.test import TestCase
from django.urls import reverse

from .models import User

PASSWORD = "Tr0ub4dor-Cat"


class RegisterTests(TestCase):
    def test_register_page_opens(self):
        response = self.client.get(reverse("accounts:register"))
        self.assertEqual(response.status_code, 200)

    def test_register_creates_user_and_logs_in(self):
        response = self.client.post(
            reverse("accounts:register"),
            {"username": "newplayer", "password1": PASSWORD, "password2": PASSWORD},
        )
        self.assertRedirects(response, reverse("accounts:player_detail", args=["newplayer"]))
        self.assertTrue(User.objects.filter(username="newplayer").exists())
        self.assertIn("_auth_user_id", self.client.session)

    def test_password_is_stored_as_hash(self):
        self.client.post(
            reverse("accounts:register"),
            {"username": "newplayer", "password1": PASSWORD, "password2": PASSWORD},
        )
        user = User.objects.get(username="newplayer")
        self.assertNotEqual(user.password, PASSWORD)
        self.assertTrue(user.check_password(PASSWORD))

    def test_different_passwords_do_not_create_user(self):
        response = self.client.post(
            reverse("accounts:register"),
            {"username": "newplayer", "password1": PASSWORD, "password2": "другой-пароль"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="newplayer").exists())


class LoginLogoutTests(TestCase):
    def setUp(self):
        User.objects.create_user(username="neo", password=PASSWORD)

    def test_login_with_correct_password(self):
        response = self.client.post(
            reverse("accounts:login"), {"username": "neo", "password": PASSWORD}
        )
        self.assertRedirects(response, reverse("web:home"))
        self.assertIn("_auth_user_id", self.client.session)
        
    def test_login_with_wrong_password_fails(self):
        response = self.client.post(
            reverse("accounts:login"), {"username": "neo", "password": "неверный"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_works_with_post(self):
        self.client.login(username="neo", password=PASSWORD)
        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, reverse("web:home"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_via_get_is_not_allowed(self):
        self.client.login(username="neo", password=PASSWORD)
        response = self.client.get(reverse("accounts:logout"))
        self.assertEqual(response.status_code, 405)


class ProfileEditTests(TestCase):
    def setUp(self):
        self.neo = User.objects.create_user(username="neo", password=PASSWORD)
        self.trinity = User.objects.create_user(
            username="trinity", password=PASSWORD, description="Поддержка"
        )

    def test_anonymous_is_redirected_to_login(self):
        response = self.client.get(reverse("accounts:profile_edit"))
        expected = f"{reverse('accounts:login')}?next={reverse('accounts:profile_edit')}"
        self.assertRedirects(response, expected)

    def test_user_can_edit_own_profile(self):
        self.client.login(username="neo", password=PASSWORD)
        response = self.client.post(
            reverse("accounts:profile_edit"),
            {"description": "Играю на AWP", "avatar_url": "https://example.com/a.png"},
        )
        self.assertRedirects(response, reverse("accounts:player_detail", args=["neo"]))
        self.neo.refresh_from_db()
        self.assertEqual(self.neo.description, "Играю на AWP")
        self.assertEqual(self.neo.avatar_url, "https://example.com/a.png")

    def test_user_cannot_make_himself_organizer(self):
        self.client.login(username="neo", password=PASSWORD)
        self.client.post(
            reverse("accounts:profile_edit"),
            {"description": "хочу права", "avatar_url": "", "is_organizer": "on"},
        )
        self.neo.refresh_from_db()
        self.assertFalse(self.neo.is_organizer)

    def test_invalid_url_is_rejected(self):
        self.client.login(username="neo", password=PASSWORD)
        response = self.client.post(
            reverse("accounts:profile_edit"),
            {"description": "новое", "avatar_url": "abc"},
        )
        self.assertEqual(response.status_code, 200)
        self.neo.refresh_from_db()
        self.assertEqual(self.neo.description, "")

    def test_editing_does_not_touch_other_users(self):
        self.client.login(username="neo", password=PASSWORD)
        self.client.post(
            reverse("accounts:profile_edit"),
            {"description": "изменил neo", "avatar_url": ""},
        )
        self.trinity.refresh_from_db()
        self.assertEqual(self.trinity.description, "Поддержка")


class PlayerPagesTests(TestCase):
    def setUp(self):
        User.objects.create_user(username="neo", password=PASSWORD)
        User.objects.create_user(username="trinity", password=PASSWORD)
        User.objects.create_user(username="morpheus", password=PASSWORD, is_organizer=True)
        User.objects.create_superuser(username="admin", password=PASSWORD)

    def usernames(self, response):
        return [player.username for player in response.context["players"]]

    def test_list_hides_superuser(self):
        response = self.client.get(reverse("accounts:player_list"))
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("admin", self.usernames(response))
        self.assertIn("neo", self.usernames(response))

    def test_search_by_part_of_name(self):
        response = self.client.get(reverse("accounts:player_list"), {"q": "ne"})
        self.assertEqual(self.usernames(response), ["neo"])

    def test_search_ignores_case(self):
        response = self.client.get(reverse("accounts:player_list"), {"q": "NE"})
        self.assertEqual(self.usernames(response), ["neo"])

    def test_only_organizers_filter(self):
        response = self.client.get(
            reverse("accounts:player_list"), {"only_organizers": "on"}
        )
        self.assertEqual(self.usernames(response), ["morpheus"])

    def test_nothing_found_shows_message(self):
        response = self.client.get(reverse("accounts:player_list"), {"q": "zzz"})
        self.assertEqual(self.usernames(response), [])
        self.assertContains(response, "Никого не найдено")

    def test_player_page_opens(self):
        response = self.client.get(reverse("accounts:player_detail", args=["neo"]))
        self.assertEqual(response.status_code, 200)

    def test_unknown_player_gives_404(self):
        response = self.client.get(reverse("accounts:player_detail", args=["nobody"]))
        self.assertEqual(response.status_code, 404)

    def test_superuser_page_gives_404(self):
        response = self.client.get(reverse("accounts:player_detail", args=["admin"]))
        self.assertEqual(response.status_code, 404)

    def test_html_in_description_is_escaped(self):
        User.objects.create_user(
            username="hacker", password=PASSWORD, description="<script>alert(1)</script>"
        )
        response = self.client.get(reverse("accounts:player_detail", args=["hacker"]))
        self.assertNotContains(response, "<script>alert(1)</script>")
        self.assertContains(response, "&lt;script&gt;")
# Create your tests here.
