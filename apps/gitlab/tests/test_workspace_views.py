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
        )
        for route_name, kwargs in routes:
            with self.subTest(route=route_name):
                response = self.client.post(reverse(route_name, kwargs=kwargs), {})
                self.assertEqual(response.status_code, 302)
