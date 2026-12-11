from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from listings.models import GlassListing

from .flow import EXCHANGE, OPEN, ORDER
from .models import ExchangeRequest, Order


def fail(message):
    raise serializers.ValidationError({'detail': message})


def set_status(items, old, new):
    """Move all listings from old to new, or fail and roll everything back."""
    ids = [i.id for i in items]
    if GlassListing.objects.filter(id__in=ids, status=old).update(status=new) != len(ids):
        fail('A listing in this request is no longer available.')


class Base(APIView):
    def data(self, item):
        user = self.request.user
        role = 'owner' if item.listing.owner_id == user.id else 'requester'
        offered = getattr(item, 'offered', None)
        return {
            'id': item.id, 'status': item.status, 'message': item.message,
            'listing': item.listing_id, 'title': item.listing.title,
            'offered': offered and {'id': offered.id, 'title': offered.title},
            'counter_note': getattr(item, 'counter_note', ''),
            'from_user': item.requester.username, 'to_user': item.listing.owner.username,
            'actions': [a for (s, a), (who, _) in self.rules.items() if s == item.status and who in (role, 'both')],
        }

    def get(self, request):
        key = 'listing__owner' if request.query_params.get('box') == 'received' else 'requester'
        return Response([self.data(i) for i in self.model.objects.filter(**{key: request.user})])

    @transaction.atomic
    def post(self, request):
        listing_id = serializers.IntegerField().run_validation(request.data.get('listing'))
        listing = get_object_or_404(GlassListing, pk=listing_id, is_hidden=False, owner__is_active=True)
        if listing.owner_id == request.user.id:
            fail('You cannot request your own listing.')
        if listing.status != 'available':
            fail('This listing is not available.')
        if (listing.listing_type == 'exchange') != (self.model is ExchangeRequest):
            fail('That request type does not fit this listing.')
        if self.model.objects.filter(listing=listing, requester=request.user, status__in=OPEN).exists():
            fail('You already have an open request for this listing.')
        extra = {}
        if self.model is ExchangeRequest:
            offered_id = serializers.IntegerField().run_validation(request.data.get('offered'))
            extra['offered'] = get_object_or_404(GlassListing, pk=offered_id, owner=request.user, status='available')
        message = serializers.CharField(max_length=300, allow_blank=True).run_validation(request.data.get('message', ''))
        item = self.model.objects.create(listing=listing, requester=request.user, message=message, **extra)
        return Response(self.data(item), status=201)

    @transaction.atomic
    def patch(self, request, pk):
        item = get_object_or_404(self.model.objects.select_for_update(), pk=pk)
        if request.user.id not in (item.requester_id, item.listing.owner_id):
            return Response(status=404)
        action = request.data.get('action')
        if action not in self.data(item)['actions']:
            fail('You cannot do that right now.')
        old, new = item.status, self.rules[(item.status, action)][1]
        items = [item.listing] + ([item.offered] if self.model is ExchangeRequest else [])
        reserving = 'accepted' if self.model is ExchangeRequest else 'confirmed'
        if new == reserving:
            set_status(items, 'available', 'reserved')
        elif new == 'cancelled' and old in (reserving, 'handed_over'):
            set_status(items, 'reserved', 'available')
        elif new == 'completed':
            set_status(items, 'reserved', 'exchanged' if self.model is ExchangeRequest else 'sold')
        if action == 'counter':
            item.counter_note = str(request.data.get('note', ''))[:300]
        item.status = new
        item.save()
        return Response(self.data(item))


class Requests(Base):
    model, rules = ExchangeRequest, EXCHANGE


class Orders(Base):
    model, rules = Order, ORDER
