from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from accounts.models import City
from listings.models import GlassListing

from .models import Donation, DonationPartner


class DonationTest(APITestCase):
    def test_donate_and_count(self):
        user = User.objects.create_user('a')
        city = City.objects.first()
        partner = DonationPartner.objects.create(name='Test camp', city=city, address='x')
        item = GlassListing.objects.create(owner=user, city=city, title='t', listing_type='free',
                                           frame_type='full_rim', lens_type='single_vision', condition='good')
        self.client.force_authenticate(user)
        r = self.client.post('/api/donations/', {'listing': item.id, 'partner': partner.id})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(self.client.get('/api/impact/').data['reused'], 0)
        Donation.objects.update(status='received')
        self.assertEqual(self.client.get('/api/impact/').data['reused'], 1)
