"""Create sample listings so a fresh deployment is not empty.

Usage:  python manage.py seed_demo
Safe to run twice. Demo users get an unusable password, so nobody can log in as them.
"""
import random
from io import BytesIO
from uuid import uuid4

from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw

from accounts.models import City, UserProfile
from listings.models import GlassListing, ListingImage, Prescription

TITLES = ['Classic black frame', 'Round metal frame', 'Light tortoise frame', 'Slim rectangle frame',
          'Retro cat-eye frame', 'Sport wrap frame', 'Thin gold frame', 'Clear acetate frame']
SPH = ['-4.00', '-3.00', '-2.50', '-2.00', '-1.50', '-1.00', '-0.50', '0.50', '1.00', '1.50', '2.00', '2.50', '3.00']
COLORS = [(214, 228, 240), (232, 222, 210), (222, 235, 222), (240, 226, 230), (226, 226, 240)]


def photo(title, rng):
    img = Image.new('RGB', (640, 480), rng.choice(COLORS))
    d = ImageDraw.Draw(img)
    for cx in (210, 430):
        d.ellipse((cx - 85, 190, cx + 85, 330), outline=(40, 44, 52), width=10)
    d.line((295, 255, 345, 255), fill=(40, 44, 52), width=10)
    d.line((125, 245, 60, 215), fill=(40, 44, 52), width=10)
    d.line((515, 245, 580, 215), fill=(40, 44, 52), width=10)
    d.text((20, 20), title, fill=(60, 64, 72))
    out = BytesIO()
    img.save(out, 'JPEG', quality=85)
    return ContentFile(out.getvalue(), name=f'{uuid4().hex}.jpg')


class Command(BaseCommand):
    help = 'Create demo users and about 20 sample listings.'

    def handle(self, *args, **options):
        if GlassListing.objects.filter(owner__username__startswith='demo_').exists():
            self.stdout.write('Demo data already exists, nothing to do.')
            return
        rng = random.Random(7)
        cities = list(City.objects.all())
        if not cities:
            self.stderr.write('No cities found. Run migrate first.')
            return
        users = []
        for n in range(1, 6):
            user = User.objects.create_user(f'demo_user{n}', email=f'demo{n}@example.com')
            user.set_unusable_password()
            user.save()
            UserProfile.objects.create(user=user, city=cities[(n * 3) % len(cities)])
            users.append(user)
        for n in range(20):
            owner = rng.choice(users)
            kind = rng.choice(['sell', 'sell', 'exchange', 'free'])
            title = rng.choice(TITLES)
            listing = GlassListing.objects.create(
                owner=owner, city=owner.profile.city, title=title, listing_type=kind,
                price=rng.choice([300, 450, 500, 650, 800]) if kind == 'sell' else 0,
                frame_type=rng.choice(['full_rim', 'half_rim', 'rimless']), lens_type='single_vision',
                condition=rng.choice(['like_new', 'good', 'fair']), description='Demo listing.')
            sph = rng.choice(SPH)
            for eye in ('R', 'L'):
                Prescription.objects.create(listing=listing, eye=eye, sph=sph, cyl=0)
            ListingImage.objects.create(listing=listing, image=photo(title, rng))
        self.stdout.write(self.style.SUCCESS('Created 5 demo users and 20 listings.'))
