from django.core.cache import cache
from rest_framework.test import APITestCase


class ThrottleTest(APITestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def test_login_is_rate_limited(self):
        codes = [self.client.post('/api/auth/login/', {'username': 'nobody', 'password': 'x'}).status_code
                 for _ in range(12)]
        self.assertEqual(codes[0], 401)
        self.assertIn(429, codes)

    def test_register_is_rate_limited(self):
        codes = [self.client.post('/api/auth/register/', {}).status_code for _ in range(12)]
        self.assertEqual(codes[0], 400)
        self.assertIn(429, codes)
