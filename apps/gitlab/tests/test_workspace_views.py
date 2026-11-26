from django.test import SimpleTestCase
from django.urls import reverse


class WorkspaceRouteTests(SimpleTestCase):
    def test_workspace_routes_are_registered(self):
        route_names = (
            "gitlab:workspace_users",
            "gitlab:workspace_projects",
            "gitlab:workspace_activity",
            "gitlab:workspace_assignments",
            "gitlab:workspace_create_department",
            "gitlab:workspace_create_team",
            "gitlab:workspace_assign_member",
            "gitlab:workspace_alerts",
            "gitlab:workspace_reports",
            "gitlab:workspace_settings",
        )
        for route_name in route_names:
            with self.subTest(route=route_name):
                self.assertTrue(reverse(route_name).startswith("/"))

    def test_workspace_views_require_authentication(self):
        route_names = (
            "gitlab:workspace_users",
            "gitlab:workspace_projects",
            "gitlab:workspace_activity",
            "gitlab:workspace_assignments",
            "gitlab:workspace_alerts",
            "gitlab:workspace_reports",
            "gitlab:workspace_settings",
        )
        for route_name in route_names:
            with self.subTest(route=route_name):
                response = self.client.get(reverse(route_name))
                self.assertEqual(response.status_code, 302)

    def test_workspace_templates_compile(self):
        from django.template.loader import get_template

        get_template("gitlab/workspace/page.html")
        get_template("gitlab/index.html")

    def test_assignment_mutations_require_authentication(self):
        routes = (
            ("gitlab:workspace_create_department", {}),
            ("gitlab:workspace_create_team", {}),
            ("gitlab:workspace_assign_member", {}),
            ("gitlab:workspace_assign_project", {}),
        )
        for route_name, kwargs in routes:
            with self.subTest(route=route_name):
                response = self.client.post(reverse(route_name, kwargs=kwargs), {})
                self.assertEqual(response.status_code, 302)


from django.contrib.auth import get_user_model
from django.test import TestCase
from apps.gitlab.models import (
    Department, GitLabUserRecord, OrganizationAuditLog, Team, TeamMember,
)


class OrganizationWorkspaceMutationTests(TestCase):
    def setUp(self):
        self.staff = get_user_model().objects.create_user(
            username="workspace-admin", email="admin@example.test",
            password="test-password", is_staff=True,
        )
        self.client.force_login(self.staff)

    def test_department_creation_is_audited(self):
        response = self.client.post(
            reverse("gitlab:workspace_create_department"),
            {"name": "Engineering", "description": "Product engineering"},
        )
        self.assertRedirects(response, reverse("gitlab:workspace_assignments"))
        department = Department.objects.get(name="Engineering")
        audit = OrganizationAuditLog.objects.get(entity_id=department.pk)
        self.assertEqual(audit.actor, self.staff)
        self.assertEqual(audit.action, OrganizationAuditLog.ACTION_CREATE)
        self.assertEqual(audit.changes["name"], "Engineering")

    def test_team_assignment_and_removal_are_audited(self):
        department = Department.objects.create(name="Engineering", slug="engineering")
        team = Team.objects.create(
            department=department, name="Platform", slug="platform"
        )
        gitlab_user = GitLabUserRecord.objects.create(
            external_id=1234, username="developer", name="Developer"
        )
        response = self.client.post(
            reverse("gitlab:workspace_assign_member"),
            {"team": str(team.pk), "gitlab_user": str(gitlab_user.pk), "role": "Backend"},
        )
        self.assertRedirects(response, reverse("gitlab:workspace_assignments"))
        assignment = TeamMember.objects.get(team=team, gitlab_user=gitlab_user)
        self.assertTrue(OrganizationAuditLog.objects.filter(
            entity_id=assignment.pk, action=OrganizationAuditLog.ACTION_ASSIGN
        ).exists())

        response = self.client.post(
            reverse("gitlab:workspace_remove_member", kwargs={"assignment_id": assignment.pk})
        )
        self.assertRedirects(response, reverse("gitlab:workspace_assignments"))
        assignment.refresh_from_db()
        self.assertFalse(assignment.is_active)
        self.assertTrue(OrganizationAuditLog.objects.filter(
            entity_id=assignment.pk, action=OrganizationAuditLog.ACTION_REMOVE
        ).exists())

    def test_non_staff_cannot_create_department(self):
        regular_user = get_user_model().objects.create_user(
            username="regular-user", email="regular@example.test",
            password="test-password", is_staff=False,
        )
        self.client.force_login(regular_user)
        response = self.client.post(
            reverse("gitlab:workspace_create_department"),
            {"name": "Forbidden", "description": ""},
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Department.objects.filter(name="Forbidden").exists())
        self.assertFalse(OrganizationAuditLog.objects.exists())


class ProjectTeamAssignmentFormTests(TestCase):
    def test_assignment_form_exposes_project_and_team_fields(self):
        from apps.gitlab.workspace_forms import ProjectTeamAssignmentForm
        form = ProjectTeamAssignmentForm()
        self.assertIn("project", form.fields)
        self.assertIn("team", form.fields)


class ProjectTeamAssignmentMutationTests(TestCase):
    def setUp(self):
        self.staff = get_user_model().objects.create_user(
            username="project-admin", password="test-password", is_staff=True
        )
        self.client.force_login(self.staff)
        self.department = Department.objects.create(name="Platform", slug="platform")
        self.team = Team.objects.create(
            department=self.department, name="Core", slug="core"
        )
        from apps.gitlab.models import GitlabProjectModel
        self.project = GitlabProjectModel.objects.create(
            name="API", gitlab_project_id="98765"
        )

    def test_project_assignment_is_created_and_audited(self):
        from apps.gitlab.models import ProjectTeamAssignment
        response = self.client.post(
            reverse("gitlab:workspace_assign_project"),
            {"project": str(self.project.pk), "team": str(self.team.pk)},
        )
        self.assertRedirects(response, reverse("gitlab:workspace_assignments"))
        assignment = ProjectTeamAssignment.objects.get(project=self.project, team=self.team)
        self.assertTrue(assignment.is_active)
        self.assertEqual(assignment.assigned_by, self.staff)
        self.assertTrue(OrganizationAuditLog.objects.filter(
            entity_id=assignment.pk, entity_type="project_team",
            action=OrganizationAuditLog.ACTION_ASSIGN,
        ).exists())

    def test_project_assignment_can_be_removed_without_deleting_history(self):
        from apps.gitlab.models import ProjectTeamAssignment
        assignment = ProjectTeamAssignment.objects.create(
            project=self.project, team=self.team, assigned_by=self.staff
        )
        response = self.client.post(
            reverse("gitlab:workspace_remove_project_assignment", kwargs={"assignment_id": assignment.pk})
        )
        self.assertRedirects(response, reverse("gitlab:workspace_assignments"))
        assignment.refresh_from_db()
        self.assertFalse(assignment.is_active)
