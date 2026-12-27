from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from projects.models import Project, Tag
from users.models import Profile


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class ProjectApiTests(TestCase):
    def setUp(self):
        self.owner = Profile.objects.create(
            username="owner", name="Project Owner", profile_image=""
        )
        self.project = Project.objects.create(
            owner=self.owner,
            title="API sample project",
            description="A project used by API smoke tests.",
            featured_image="",
        )
        self.client = APIClient()

    def test_project_list_and_detail_are_available(self):
        list_response = self.client.get("/api/projects/")
        detail_response = self.client.get(f"/api/projects/{self.project.id}")

        self.assertEqual(list_response.status_code, 200)
        self.assertEqual(detail_response.status_code, 200)
        self.assertEqual(detail_response.data["title"], "API sample project")

    def test_api_root_lists_routes(self):
        response = self.client.get("/api/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            {"method": "POST", "path": "/api/projects/<id>/vote/"},
            response.data,
        )
        self.assertIn(
            {"method": "DELETE", "path": "/api/remove-tag/"},
            response.data,
        )

    def test_vote_requires_authentication(self):
        response = self.client.post(
            f"/api/projects/{self.project.id}/vote/", {"value": "Up"}, format="json"
        )

        self.assertIn(response.status_code, (401, 403))

    def test_authenticated_user_can_vote(self):
        user = User.objects.create_user(username="reviewer", password="test-pass-123")
        self.client.force_authenticate(user=user)

        response = self.client.post(
            f"/api/projects/{self.project.id}/vote/", {"value": "Up"}, format="json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["vote_total"], 1)
        self.assertEqual(response.data["vote_ratio"], 100.0)

    def test_token_issue_and_refresh(self):
        User.objects.create_user(username="token-user", password="test-pass-123")

        token_response = self.client.post(
            "/api/users/token/",
            {"username": "token-user", "password": "test-pass-123"},
            format="json",
        )
        self.assertEqual(token_response.status_code, 200)
        self.assertIn("refresh", token_response.data)
        self.assertIn("access", token_response.data)

        refresh_response = self.client.post(
            "/api/users/token/refresh/",
            {"refresh": token_response.data["refresh"]},
            format="json",
        )
        self.assertEqual(refresh_response.status_code, 200)
        self.assertIn("access", refresh_response.data)

    def test_remove_tag_rejects_anonymous_request(self):
        tag = Tag.objects.create(name="Python")
        self.project.tags.add(tag)

        response = self.client.delete(
            "/api/remove-tag/",
            {"project": str(self.project.id), "tag": str(tag.id)},
            format="json",
        )

        self.assertIn(response.status_code, (401, 403))
        self.assertTrue(self.project.tags.filter(id=tag.id).exists())

    def test_remove_tag_requires_project_ownership(self):
        tag = Tag.objects.create(name="Python")
        self.project.tags.add(tag)
        user = User.objects.create_user(username="not-owner", password="test-pass-123")
        self.client.force_authenticate(user=user)

        response = self.client.delete(
            "/api/remove-tag/",
            {"project": str(self.project.id), "tag": str(tag.id)},
            format="json",
        )

        self.assertEqual(response.status_code, 403)
        self.assertTrue(self.project.tags.filter(id=tag.id).exists())

    def test_project_owner_can_remove_tag(self):
        tag = Tag.objects.create(name="Python")
        self.project.tags.add(tag)
        user = User.objects.create_user(username="project-owner", password="test-pass-123")
        self.project.owner = user.profile
        self.project.save(update_fields=["owner"])
        self.client.force_authenticate(user=user)

        response = self.client.delete(
            "/api/remove-tag/",
            {"project": str(self.project.id), "tag": str(tag.id)},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(self.project.tags.filter(id=tag.id).exists())
