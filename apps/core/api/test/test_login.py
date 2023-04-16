from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from user.models import User
import jwt


class LoginTest(APITestCase):

    def setUp(self):
        self.password = 'Pas$w0rd'
        self.user = User.objects.create_user('username', self.password)
        self.user.set_password(self.password)
        self.user.save()

    def test_login_successful(self):
        self.assertTrue(self.client.login(username=self.user.username, password=self.password))

    def test_post_login_successful(self):
        url = reverse('login_token')
        data = {
            'username': self.user.username,
            'password': self.password
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.json()['access'])
        json = response.json()
        data = jwt.decode(json['access'], None, None)
        self.assertIn('name', data)
        self.assertIn('username', data)
        self.assertIn('user_id', data)

    def test_post_login_not_successful(self):
        url = reverse('login_token')
        data = {
            'username': self.user.username,
            'password': 'kkk'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_post_login_not_successful_user(self):
        url = reverse('login_token')
        data = {
            'username': 'user_crazy',
            'password': 'kkk'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

