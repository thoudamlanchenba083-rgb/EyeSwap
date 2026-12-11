import json
import tempfile
from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image
from rest_framework.test import APITestCase

from accounts.models import City, UserProfile
from listings.models import GlassListing


def image_file(fmt='PNG', name='p.png', size=(10, 10)):
    buf = BytesIO()
    Image.new('RGB', size).save(buf, fmt)
    return SimpleUploadedFile(name, buf.getvalue(), f'image/{fmt.lower()}')


def listing_payload(photo, **extra):
    eye = json.dumps({'sph': '2.50', 'cyl': '0', 'axis': ''})
    data = {'title': 'Frame', 'listing_type': 'free', 'frame_type': 'full_rim',
            'lens_type': 'single_vision', 'condition': 'good',
            'right': eye, 'left': eye, 'photos': [photo]}
    data.update(extra)
    return data


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class ListingSecurityTest(APITestCase):
    def setUp(self):
        self.city = City.objects.first()
        self.owner = User.objects.create_user('owner')
        self.other = User.objects.create_user('other')
        UserProfile.objects.create(user=self.owner, city=self.city)
        self.item = GlassListing.objects.create(
            owner=self.owner, city=self.city, title='Mine', listing_type='free',
            frame_type='full_rim', lens_type='single_vision', condition='good')
        self.url = f'/api/listings/{self.item.id}/'

    def test_anonymous_cannot_create(self):
        r = self.client.post('/api/listings/', listing_payload(image_file()), format='multipart')
        self.assertEqual(r.status_code, 401)

    def test_anonymous_can_read(self):
        self.assertEqual(self.client.get(self.url).status_code, 200)

    def test_other_user_cannot_delete(self):
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.delete(self.url).status_code, 403)
        self.assertTrue(GlassListing.objects.filter(pk=self.item.id).exists())

    def test_owner_can_delete(self):
        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.delete(self.url).status_code, 204)

    def test_reserved_listing_cannot_be_deleted(self):
        GlassListing.objects.filter(pk=self.item.id).update(status='reserved')
        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.delete(self.url).status_code, 400)

    def test_hidden_listing_not_visible_to_others(self):
        GlassListing.objects.filter(pk=self.item.id).update(is_hidden=True)
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.get(self.url).status_code, 200)

    def test_my_listings_requires_login_and_shows_only_mine(self):
        self.assertEqual(self.client.get('/api/listings/mine/').status_code, 401)
        self.client.force_authenticate(self.other)
        self.assertEqual(len(self.client.get('/api/listings/mine/').data), 0)
        self.client.force_authenticate(self.owner)
        self.assertEqual(len(self.client.get('/api/listings/mine/').data), 1)

    def test_gif_upload_rejected(self):
        self.client.force_authenticate(self.owner)
        r = self.client.post('/api/listings/', listing_payload(image_file('GIF', 'p.gif')), format='multipart')
        self.assertEqual(r.status_code, 400)

    def test_non_image_upload_rejected(self):
        self.client.force_authenticate(self.owner)
        fake = SimpleUploadedFile('p.png', b'this is not an image', 'image/png')
        r = self.client.post('/api/listings/', listing_payload(fake), format='multipart')
        self.assertEqual(r.status_code, 400)

    def test_oversized_upload_rejected(self):
        self.client.force_authenticate(self.owner)
        big = SimpleUploadedFile('p.png', image_file().read() + b'0' * (5 * 1024 * 1024), 'image/png')
        r = self.client.post('/api/listings/', listing_payload(big), format='multipart')
        self.assertEqual(r.status_code, 400)

    def test_prescription_limits(self):
        self.client.force_authenticate(self.owner)
        for bad in ({'sph': '21', 'cyl': '0'}, {'sph': '1', 'cyl': '1', 'axis': '10'},
                    {'sph': '1', 'cyl': '-1', 'axis': ''}, {'sph': '1', 'cyl': '-1', 'axis': '200'}):
            eye = json.dumps(bad)
            r = self.client.post('/api/listings/', listing_payload(image_file(), right=eye), format='multipart')
            self.assertEqual(r.status_code, 400, bad)

    def test_sell_listing_needs_price(self):
        self.client.force_authenticate(self.owner)
        r = self.client.post('/api/listings/', listing_payload(image_file(), listing_type='sell'), format='multipart')
        self.assertEqual(r.status_code, 400)
