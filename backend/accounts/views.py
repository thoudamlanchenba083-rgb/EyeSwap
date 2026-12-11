from django.db.models import Q
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .models import City, UserProfile
from .serializers import CitySerializer, ProfileFields, RegisterSerializer


def me_data(user):
    profile = UserProfile.objects.filter(user=user).select_related('city').first()
    return {
        'username': user.username,
        'email': user.email,
        'phone': profile.phone if profile else '',
        'city': CitySerializer(profile.city).data if profile else None,
    }


class RegisterView(APIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'register'
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(me_data(serializer.save()), status=201)


class MeView(APIView):
    def get(self, request):
        return Response(me_data(request.user))

    def patch(self, request):
        serializer = ProfileFields(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        if data:
            profile = UserProfile.objects.filter(user=request.user).first()
            if profile is None and 'city' not in data:
                return Response({'city': ['Choose a city.']}, status=400)
            UserProfile.objects.update_or_create(user=request.user, defaults=data)
        return Response(me_data(request.user))


class CityList(generics.ListAPIView):
    serializer_class = CitySerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        q = self.request.query_params.get('search', '')
        return City.objects.filter(Q(name__icontains=q) | Q(state__icontains=q))
