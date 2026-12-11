from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from accounts.models import City
from listings.models import GlassListing


class FlowTest(APITestCase):
    def test_exchange_and_purchase(self):
        a, b, c = (User.objects.create_user(n) for n in 'abc')

        def make(owner, kind):
            return GlassListing.objects.create(owner=owner, city=City.objects.first(), title=kind, listing_type=kind,
                                               frame_type='full_rim', lens_type='single_vision', condition='good')

        def call(user, method, url, **data):
            self.client.force_authenticate(user)
            return getattr(self.client, method)(f'/api/{url}', data, format='json')

        wanted, offer_b, offer_c = make(a, 'exchange'), make(b, 'exchange'), make(c, 'exchange')
        first = call(b, 'post', 'requests/', listing=wanted.id, offered=offer_b.id).data['id']
        second = call(c, 'post', 'requests/', listing=wanted.id, offered=offer_c.id).data['id']
        self.assertEqual(call(a, 'patch', f'requests/{first}/respond/', action='accept').status_code, 200)
        self.assertEqual(call(a, 'patch', f'requests/{second}/respond/', action='accept').status_code, 400)
        self.assertEqual(call(b, 'patch', f'requests/{first}/respond/', action='complete').data['status'], 'completed')

        item = make(a, 'sell')
        self.assertEqual(call(a, 'post', 'orders/', listing=item.id).status_code, 400)
        order = call(b, 'post', 'orders/', listing=item.id).data['id']
        for user, action in [(a, 'confirm'), (a, 'hand_over'), (b, 'complete')]:
            self.assertEqual(call(user, 'patch', f'orders/{order}/status/', action=action).status_code, 200)
        item.refresh_from_db()
        self.assertEqual(item.status, 'sold')
