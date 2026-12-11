import json
import tempfile
from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image
from rest_framework.test import APITestCase

from accounts.models import City, UserProfile


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class ListingTest(APITestCase):
    def test_create_validate_and_owner_only(self):
        owner, other = User.objects.create_user('a'), User.objects.create_user('b')
        UserProfile.objects.create(user=owner, city=City.objects.first())
        self.client.force_authenticate(owner)

        def post(sph):
            buf = BytesIO()
            Image.new('RGB', (10, 10)).save(buf, 'PNG')
            eye = json.dumps({'sph': sph, 'cyl': '0', 'axis': ''})
            return self.client.post('/api/listings/', {
                'title': 'Frame', 'listing_type': 'free', 'frame_type': 'full_rim',
                'lens_type': 'single_vision', 'condition': 'good', 'right': eye, 'left': eye,
                'photos': [SimpleUploadedFile('p.png', buf.getvalue(), 'image/png')]}, format='multipart')

        self.assertEqual(post('2.10').status_code, 400)
        created = post('2.50')
        self.assertEqual(created.status_code, 201, created.data)
        self.client.force_authenticate(other)
        url = f"/api/listings/{created.data['id']}/"
        self.assertEqual(self.client.patch(url, {'title': 'x'}).status_code, 403)
