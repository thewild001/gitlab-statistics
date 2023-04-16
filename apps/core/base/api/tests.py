from rest_framework.test import APITestCase, APIClient

from user.models import User


class BaseAPITest(APITestCase):
    NUMBER_PER_PAGE = 5

    @classmethod
    def setUpTestData(cls):
        cls.password = 'Pas$w0rd'
        cls.username = 'test_user'
        cls.user = User.objects.create_user(cls.username, cls.password)
        cls.user.set_password(cls.password)
        cls.user.save()

        cls.admin_username = 'test_admin'
        cls.admin_password = 'test_admin'

        cls.admin_user = User.objects.create_superuser(cls.admin_username, cls.admin_password)
        cls.admin_user.set_password(cls.admin_password)
        cls.admin_user.save()

    def setUp(self):
        self.client.login(username=self.username, password=self.password)

        self.client_admin = APIClient()
        self.client_admin.login(username=self.admin_username, password=self.admin_password)


