from django.urls import reverse
from rest_framework import status

from apps.core.base.test import BaseAPITest


class ViewTest(BaseAPITest):

    def test_index(self):
        url = reverse('index')

        response = self.client.get(url)
        self.assertEqual(status.HTTP_200_OK, response.status_code)