from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from accounts.models import City
from listings.models import GlassListing


class ChatTest(APITestCase):
    def test_privacy_and_unread(self):
        seller, buyer, stranger = (User.objects.create_user(n) for n in ('s', 'b', 'x'))
        item = GlassListing.objects.create(owner=seller, city=City.objects.first(), title='t', listing_type='free',
                                           frame_type='full_rim', lens_type='single_vision', condition='good')
        self.client.force_authenticate(buyer)
        url = f"/api/conversations/{self.client.post('/api/conversations/', {'listing': item.id}).data['id']}/messages/"
        self.client.post(url, {'text': 'hello'})
        self.assertIsNone(self.client.get(url).data['contact'])
        self.client.force_authenticate(stranger)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_authenticate(seller)
        self.assertEqual(self.client.get('/api/conversations/').data[0]['unread'], 1)
