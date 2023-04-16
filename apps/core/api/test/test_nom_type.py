from django.urls import reverse
from rest_framework import status

from core.api.generics.test_base import BaseAPITest


class NomTypeListTest(BaseAPITest):
    fixtures = ['data.json']
    url = reverse("core_api:nomtype-list")

    def setUp(self):
        super().setUp()

    def test_list(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)