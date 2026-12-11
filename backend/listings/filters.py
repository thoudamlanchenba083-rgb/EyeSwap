from math import cos, radians

from django.db.models import F, FloatField, Q, Value
from rest_framework import serializers

from .models import GlassListing, Prescription


class FilterParams(serializers.Serializer):
    sph_min = serializers.DecimalField(max_digits=4, decimal_places=2, required=False)
    sph_max = serializers.DecimalField(max_digits=4, decimal_places=2, required=False)
    cyl_min = serializers.DecimalField(max_digits=4, decimal_places=2, required=False)
    cyl_max = serializers.DecimalField(max_digits=4, decimal_places=2, required=False)
    price_min = serializers.IntegerField(min_value=0, required=False)
    price_max = serializers.IntegerField(min_value=0, required=False)
    city = serializers.IntegerField(required=False)
    listing_type = serializers.CharField(required=False)
    frame_type = serializers.CharField(required=False)
    condition = serializers.CharField(required=False)
    sort = serializers.ChoiceField(['newest', 'price', 'nearest'], default='newest')


def filter_listings(params, user):
    s = FilterParams(data={k: v for k, v in params.items() if v != ''})
    s.is_valid(raise_exception=True)
    p = s.validated_data
    qs = GlassListing.objects.filter(status='available', is_hidden=False, owner__is_active=True)

    for key, lookup in [('city', 'city_id'), ('listing_type', 'listing_type'), ('frame_type', 'frame_type'),
                        ('condition', 'condition'), ('price_min', 'price__gte'), ('price_max', 'price__lte')]:
        if key in p:
            qs = qs.filter(**{lookup: p[key]})

    # BOTH eyes must be in range: drop a listing if either eye falls outside.
    outside = Q()
    for key, lookup in [('sph_min', 'sph__lt'), ('sph_max', 'sph__gt'), ('cyl_min', 'cyl__lt'), ('cyl_max', 'cyl__gt')]:
        if key in p:
            outside |= Q(**{lookup: p[key]})
    if outside:
        qs = qs.exclude(id__in=Prescription.objects.filter(outside).values('listing_id'))

    if p['sort'] == 'price':
        return qs.order_by('price', '-created_at')
    if p['sort'] == 'nearest':
        profile = getattr(user, 'profile', None)
        if not profile:
            raise serializers.ValidationError({'sort': 'Log in with a city to sort by nearest.'})
        lat = float(profile.lat if profile.lat is not None else profile.city.lat or 0)
        lng = float(profile.lng if profile.lng is not None else profile.city.lng or 0)
        dy = F('city__lat') - Value(lat)
        dx = (F('city__lng') - Value(lng)) * Value(cos(radians(lat)))
        distance = dy * dy + dx * dx  # approximate, good enough for ordering
        distance.output_field = FloatField()
        return qs.annotate(distance=distance).order_by(F('distance').asc(nulls_last=True), '-created_at')
    return qs.order_by('-created_at')
