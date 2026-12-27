from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.urls import reverse

from projects.models import Project
from users.models import Profile


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class ProjectDetailTests(TestCase):
    def setUp(self):
        self.owner = Profile.objects.create(
            username="owner", name="Project Owner", profile_image=""
        )
        self.project = Project.objects.create(
            owner=self.owner,
            title="Sample project",
            description="A demo project description.",
            featured_image="",
        )

    def test_anonymous_visitor_can_open_project_detail(self):
        response = self.client.get(reverse("project", args=[self.project.id]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sample project")
        self.assertContains(response, "Please login to leave a review")

    def test_authenticated_visitor_can_open_review_form(self):
        user = User.objects.create_user(username="reviewer", password="test-pass-123")
        user.profile.name = "Reviewer"
        user.profile.save()
        self.client.force_login(user)

        response = self.client.get(reverse("project", args=[self.project.id]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Add Review")
