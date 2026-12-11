from django.db.models import Q
from rest_framework import generics, permissions
from rest_framework.exceptions import ValidationError
from rest_framework.pagination import PageNumberPagination

from .filters import filter_listings
from .models import GlassListing
from .serializers import ListingSerializer


class IsOwnerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return request.method in permissions.SAFE_METHODS or obj.owner == request.user


class Pages(PageNumberPagination):
    page_size = 12


class ListingListCreate(generics.ListCreateAPIView):
    serializer_class = ListingSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    pagination_class = Pages

    def get_queryset(self):
        qs = filter_listings(self.request.query_params, self.request.user)
        return qs.select_related('city').prefetch_related('images', 'prescriptions')

    def perform_create(self, serializer):
        profile = getattr(self.request.user, 'profile', None)
        if not profile:
            raise ValidationError({'city': 'Add a city to your profile first.'})
        serializer.save(owner=self.request.user, city=profile.city, status='available')


class MyListings(generics.ListAPIView):
    serializer_class = ListingSerializer

    def get_queryset(self):
        return GlassListing.objects.filter(owner=self.request.user)


class ListingDetail(generics.RetrieveUpdateDestroyAPIView):
    def get_queryset(self):
        visible = Q(is_hidden=False, owner__is_active=True)
        if self.request.user.is_authenticated:
            visible |= Q(owner=self.request.user)
        return GlassListing.objects.filter(visible)

    serializer_class = ListingSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]

    def perform_destroy(self, instance):
        if instance.status == 'reserved':
            raise ValidationError({'status': 'This listing is reserved. Cancel the request first.'})
        instance.delete()
