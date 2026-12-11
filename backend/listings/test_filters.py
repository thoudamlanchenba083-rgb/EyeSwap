from django.contrib.auth.models import User
from rest_framework.test import APITestCase

from accounts.models import City

from .models import GlassListing, Prescription


class FilterTest(APITestCase):
    def test_power_city_and_price(self):
        user = User.objects.create_user('a')
        chennai, delhi = City.objects.get(name='Chennai'), City.objects.get(name='Delhi')

        def make(title, city, price, right, left):
            item = GlassListing.objects.create(
                owner=user, city=city, title=title, price=price, listing_type='sell',
                frame_type='full_rim', lens_type='single_vision', condition='good')
            Prescription.objects.create(listing=item, eye='R', sph=right)
            Prescription.objects.create(listing=item, eye='L', sph=left)

        make('match', chennai, 400, 2.5, 2.5)
        make('one eye wrong', chennai, 400, 2.5, 4)
        make('too costly', chennai, 900, 2.5, 2.5)
        make('far', delhi, 400, 2.5, 2.5)
        r = self.client.get(f'/api/listings/?sph_min=2.5&sph_max=2.5&city={chennai.id}&price_max=500')
        self.assertEqual([x['title'] for x in r.data['results']], ['match'])
