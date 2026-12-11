from decimal import Decimal

from django.db import transaction
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from listings.models import GlassListing
from listings.serializers import ListingSerializer, PrescriptionSerializer

from .engine import haversine_km, match
from .models import MyPrescription


class MySerializer(serializers.Serializer):
    right = serializers.DictField()
    left = serializers.DictField()

    def validate(self, data):
        eyes = []
        for field, eye in (('right', 'R'), ('left', 'L')):
            values = {k: v for k, v in data[field].items() if v not in ('', None)}
            s = PrescriptionSerializer(data={**values, 'eye': eye})
            s.is_valid(raise_exception=True)
            eyes.append(s.validated_data)
        return {'eyes': eyes}


def my_data(user):
    return {('right' if e.eye == 'R' else 'left'): PrescriptionSerializer(e).data for e in user.my_eyes.all()}


class MyPrescriptionView(APIView):
    def get(self, request):
        return Response(my_data(request.user))

    @transaction.atomic
    def post(self, request):
        s = MySerializer(data=request.data)
        s.is_valid(raise_exception=True)
        request.user.my_eyes.all().delete()
        for eye in s.validated_data['eyes']:
            MyPrescription.objects.create(user=request.user, **eye)
        return Response(my_data(request.user))


class Params(serializers.Serializer):
    # capped at 0.50 so nobody can loosen matching to an unsafe level
    tolerance = serializers.DecimalField(max_digits=3, decimal_places=2, min_value=Decimal('0'),
                                         max_value=Decimal('0.5'), default=Decimal('0.25'))


class MatchesView(APIView):
    def get(self, request):
        params = Params(data=request.query_params)
        params.is_valid(raise_exception=True)
        mine = {e.eye: e for e in request.user.my_eyes.all()}
        if len(mine) < 2:
            raise serializers.ValidationError({'prescription': 'Save your prescription first.'})
        profile = getattr(request.user, 'profile', None)

        def distance(city):
            if not profile:
                return float('inf')
            if city.id == profile.city_id:
                return 0
            lat = profile.lat if profile.lat is not None else profile.city.lat
            lng = profile.lng if profile.lng is not None else profile.city.lng
            if None in (lat, lng, city.lat, city.lng):
                return float('inf')
            return haversine_km(lat, lng, city.lat, city.lng)

        found = []
        listings = (GlassListing.objects.filter(status='available', is_hidden=False, owner__is_active=True).exclude(owner=request.user)
                    .select_related('city').prefetch_related('prescriptions', 'images').order_by('-created_at'))
        for item in listings:
            result = match(mine, {e.eye: e for e in item.prescriptions.all()},
                           item.lens_type != 'single_vision', params.validated_data['tolerance'])
            if result:
                found.append((result[0], distance(item.city), result[1], item))
        found.sort(key=lambda f: f[:2])  # stable sort keeps newest first on ties
        context = {'request': request}
        return Response([{**ListingSerializer(item, context=context).data, 'match': badge}
                         for _, _, badge, item in found[:50]])
