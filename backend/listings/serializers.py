from decimal import Decimal
from io import BytesIO
from uuid import uuid4

from django.core.files.base import ContentFile
from django.db import transaction
from PIL import Image, ImageOps
from rest_framework import serializers

from engagement.models import Donation, DonationPartner

from .models import GlassListing, ListingImage, Prescription


class PrescriptionSerializer(serializers.ModelSerializer):
    sph = serializers.DecimalField(max_digits=4, decimal_places=2, min_value=Decimal('-20'), max_value=Decimal('20'))
    cyl = serializers.DecimalField(max_digits=4, decimal_places=2, min_value=Decimal('-6'), max_value=Decimal('0'), default=Decimal('0'))
    axis = serializers.IntegerField(min_value=0, max_value=180, required=False, allow_null=True)
    add = serializers.DecimalField(max_digits=3, decimal_places=2, min_value=Decimal('0.25'), max_value=Decimal('4'), required=False, allow_null=True)

    class Meta:
        model = Prescription
        fields = ['eye', 'sph', 'cyl', 'axis', 'add']

    def validate(self, data):
        for key in ('sph', 'cyl', 'add'):
            if data.get(key) is not None and data[key] % Decimal('0.25'):
                raise serializers.ValidationError(f'{key.upper()} must be in steps of 0.25.')
        if data['cyl'] and data.get('axis') is None:
            raise serializers.ValidationError('AXIS is required when CYL is not zero.')
        return data


def clean_photo(upload):
    """Re-save the photo so hidden data such as GPS location is removed."""
    if upload.size > 5 * 1024 * 1024:
        raise serializers.ValidationError('Each photo must be under 5 MB.')
    upload.seek(0)
    img = Image.open(upload)
    if img.format not in ('JPEG', 'PNG', 'WEBP'):
        raise serializers.ValidationError('Use JPEG, PNG or WEBP photos.')
    out = BytesIO()
    ImageOps.exif_transpose(img).convert('RGB').save(out, 'JPEG', quality=85)
    return ContentFile(out.getvalue(), name=f'{uuid4().hex}.jpg')


class ListingSerializer(serializers.ModelSerializer):
    right = serializers.JSONField(write_only=True)
    left = serializers.JSONField(write_only=True)
    photos = serializers.ListField(child=serializers.ImageField(), write_only=True, min_length=1, max_length=5)
    pd = serializers.DecimalField(max_digits=4, decimal_places=1, min_value=Decimal('45'), max_value=Decimal('80'), required=False, allow_null=True)
    prescriptions = PrescriptionSerializer(many=True, read_only=True)
    images = serializers.SerializerMethodField()
    donate_to = serializers.IntegerField(write_only=True, required=False)
    city_name = serializers.CharField(source='city.name', read_only=True)
    is_owner = serializers.SerializerMethodField()

    class Meta:
        model = GlassListing
        exclude = ['owner', 'city']
        read_only_fields = ['is_hidden']

    def get_images(self, obj):
        return [self.context['request'].build_absolute_uri(i.image.url) for i in obj.images.all()]

    def get_is_owner(self, obj):
        return obj.owner_id == self.context['request'].user.id

    def validate_photos(self, photos):
        return [clean_photo(p) for p in photos]

    def _eye(self, value, eye):
        if not isinstance(value, dict):
            raise serializers.ValidationError({eye: 'Invalid prescription.'})
        s = PrescriptionSerializer(data={**{k: v for k, v in value.items() if v != ''}, 'eye': eye})
        s.is_valid(raise_exception=True)
        return s.validated_data

    def validate(self, data):
        if self.instance and self.instance.status in ('reserved', 'donated'):
            raise serializers.ValidationError('A reserved or donated listing cannot be changed.')
        if data.get('status') in ('reserved', 'donated'):
            raise serializers.ValidationError({'status': 'This status cannot be set by hand.'})
        for field, eye in (('right', 'R'), ('left', 'L')):
            if field in data:
                data[field] = self._eye(data[field], eye)
        kind = data.get('listing_type', getattr(self.instance, 'listing_type', None))
        if kind != 'sell':
            data['price'] = 0
        elif not data.get('price', getattr(self.instance, 'price', 0)):
            raise serializers.ValidationError({'price': 'Enter a price for items you are selling.'})
        return data

    @transaction.atomic
    def create(self, data):
        eyes = [data.pop('right'), data.pop('left')]
        photos = data.pop('photos')
        partner = None
        if 'donate_to' in data:
            partner = DonationPartner.objects.filter(pk=data.pop('donate_to'), active=True).first()
            if not partner:
                raise serializers.ValidationError({'donate_to': 'Choose a donation partner.'})
            data.update(status='donated', listing_type='free', price=0)
        listing = GlassListing.objects.create(**data)
        if partner:
            Donation.objects.create(listing=listing, partner=partner)
        for eye in eyes:
            Prescription.objects.create(listing=listing, **eye)
        for photo in photos:
            ListingImage.objects.create(listing=listing, image=photo)
        return listing

    @transaction.atomic
    def update(self, listing, data):
        data.pop('photos', None)
        data.pop('donate_to', None)
        for eye in (data.pop('right', None), data.pop('left', None)):
            if eye:
                Prescription.objects.update_or_create(listing=listing, eye=eye['eye'], defaults=eye)
        return super().update(listing, data)
