from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from accounts.models import City
from listings.models import GlassListing


class ReportTest(APITestCase):
    def test_three_reports_hide_listing_and_owner_cannot_unhide(self):
        owner = User.objects.create_user('o')
        item = GlassListing.objects.create(owner=owner, city=City.objects.first(), title='t', listing_type='free',
                                           frame_type='full_rim', lens_type='single_vision', condition='good')
        for name in 'abc':
            self.client.force_authenticate(User.objects.create_user(name))
            self.client.post('/api/reports/', {'listing': item.id, 'reason': 'fake'})
        self.assertEqual(self.client.get(f'/api/listings/{item.id}/').status_code, 404)
        self.client.force_authenticate(owner)
        self.client.patch(f'/api/listings/{item.id}/', {'is_hidden': False})
        item.refresh_from_db()
        self.assertTrue(item.is_hidden)
