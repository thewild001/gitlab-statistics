from django.urls import reverse
from rest_framework import status

from core.api.generics.test_base import BaseAPITest
from django.contrib.auth.models import Group

class PermissionListTest(BaseAPITest):
    """
    Test to check the list permission
    """
    def setUp(self):
        super().setUp()
        self.url = reverse("permission_api:permission-list")

    def test_permission_list(self):
        """
        check permission listings
        """
        response = self.client.get(self.url, data={"limit": self.NUMBER_PER_PAGE})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        count = response.json()["results"]
        self.assertEqual(len(count), self.NUMBER_PER_PAGE)

class PermissionGroupListTest(BaseAPITest):
    """
    Test to check the groups permissions list
    """
    fixtures = ['users.json']

    def setUp(self):
        super().setUp()
        self.url = reverse("permission_api:group-list")

    def test_group_permission_list(self):
        """
        check permission groups listings
        """
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.json().get("count"),
            Group.objects.all().count(),
        )