from rest_framework.test import APITestCase

from .models import City


class AuthFlowTest(APITestCase):
    def test_register_login_me(self):
        city = City.objects.get(name='Chennai')
        creds = {'username': 'asha', 'password': 'Str0ng-pass-123'}
        r = self.client.post('/api/auth/register/', {**creds, 'email': 'a@x.com', 'city': city.id})
        self.assertEqual(r.status_code, 201)
        token = self.client.post('/api/auth/login/', creds).data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        self.assertEqual(self.client.get('/api/auth/me/').data['city']['name'], 'Chennai')
