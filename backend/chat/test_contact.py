from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from accounts.models import City, UserProfile
from listings.models import GlassListing
from transactions.models import Order


class ContactRevealTest(APITestCase):
    def setUp(self):
        city = City.objects.first()
        self.seller = User.objects.create_user('seller', email='seller@example.com')
        self.buyer = User.objects.create_user('buyer', email='buyer@example.com')
        UserProfile.objects.create(user=self.seller, city=city, phone='9876543210')
        self.item = GlassListing.objects.create(
            owner=self.seller, city=city, title='t', listing_type='sell', price=300,
            frame_type='full_rim', lens_type='single_vision', condition='good')
        self.client.force_authenticate(self.buyer)
        chat = self.client.post('/api/conversations/', {'listing': self.item.id}).data['id']
        self.url = f'/api/conversations/{chat}/messages/'

    def test_phone_hidden_until_order_confirmed(self):
        self.assertIsNone(self.client.get(self.url).data['contact'])
        order = Order.objects.create(listing=self.item, requester=self.buyer, status='pending')
        self.assertIsNone(self.client.get(self.url).data['contact'])
        order.status = 'confirmed'
        order.save()
        contact = self.client.get(self.url).data['contact']
        self.assertEqual(contact['phone'], '9876543210')

    def test_cannot_chat_on_own_listing(self):
        self.client.force_authenticate(self.seller)
        r = self.client.post('/api/conversations/', {'listing': self.item.id})
        self.assertEqual(r.status_code, 400)

    def test_cannot_message_in_someone_elses_chat(self):
        stranger = User.objects.create_user('stranger')
        self.client.force_authenticate(stranger)
        self.assertEqual(self.client.post(self.url, {'text': 'hi'}).status_code, 404)

    def test_message_requires_login(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.post(self.url, {'text': 'hi'}).status_code, 401)
