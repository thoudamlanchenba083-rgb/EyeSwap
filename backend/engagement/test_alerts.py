from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from accounts.models import City
from listings.models import GlassListing, Prescription

from .models import Notification


class AlertTest(APITestCase):
    def test_saved_search_creates_notification(self):
        seeker, seller = User.objects.create_user('a'), User.objects.create_user('b')
        self.client.force_authenticate(seeker)
        r = self.client.post('/api/saved-searches/', {'params': {'sph_min': '2.5', 'sph_max': '2.5'}}, format='json')
        self.assertEqual(r.status_code, 201)
        with self.captureOnCommitCallbacks(execute=True):
            item = GlassListing.objects.create(owner=seller, city=City.objects.first(), title='t', listing_type='free',
                                               frame_type='full_rim', lens_type='single_vision', condition='good')
            for eye in 'RL':
                Prescription.objects.create(listing=item, eye=eye, sph=2.5)
        self.assertEqual(Notification.objects.filter(user=seeker).count(), 1)
