from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from listings.models import GlassListing
from transactions.models import ExchangeRequest, Order

from .models import Conversation


def mine(user):
    return Conversation.objects.filter(Q(buyer=user) | Q(seller=user))


def contact(chat, other):
    """Contact details are shared only once a request between these two is accepted."""
    deal = {'listing': chat.listing, 'requester': chat.buyer}
    accepted = (Order.objects.filter(**deal, status__in=['confirmed', 'handed_over', 'completed']).exists()
                or ExchangeRequest.objects.filter(**deal, status__in=['accepted', 'completed']).exists())
    if not accepted:
        return None
    profile = getattr(other, 'profile', None)
    return {'email': other.email, 'phone': profile.phone if profile else ''}


def summary(chat, user):
    other = chat.seller if chat.buyer_id == user.id else chat.buyer
    return {'id': chat.id, 'title': chat.listing.title, 'with': other.username,
            'unread': chat.messages.filter(read=False).exclude(sender=user).count()}


class Conversations(APIView):
    def get(self, request):
        return Response([summary(c, request.user) for c in mine(request.user).order_by('-id')])

    def post(self, request):
        listing_id = serializers.IntegerField().run_validation(request.data.get('listing'))
        listing = get_object_or_404(GlassListing, pk=listing_id, is_hidden=False, owner__is_active=True)
        if listing.owner_id == request.user.id:
            raise serializers.ValidationError({'detail': 'This is your own listing.'})
        chat, _ = Conversation.objects.get_or_create(listing=listing, buyer=request.user, seller=listing.owner)
        return Response(summary(chat, request.user))


class Messages(APIView):
    throttle_scope = 'message'

    def get_throttles(self):
        return [ScopedRateThrottle()] if self.request.method == 'POST' else []

    def get(self, request, pk):
        chat = get_object_or_404(mine(request.user), pk=pk)
        chat.messages.exclude(sender=request.user).update(read=True)
        other = chat.seller if chat.buyer_id == request.user.id else chat.buyer
        return Response({
            **summary(chat, request.user),
            'contact': contact(chat, other),
            'messages': [{'id': m.id, 'text': m.text, 'mine': m.sender_id == request.user.id}
                         for m in chat.messages.all()],
        })

    def post(self, request, pk):
        chat = get_object_or_404(mine(request.user), pk=pk)
        text = serializers.CharField(max_length=1000).run_validation(request.data.get('text', ''))
        chat.messages.create(sender=request.user, text=text)
        return Response(status=201)
