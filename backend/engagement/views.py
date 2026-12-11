from django.conf import settings
from django.db import transaction
from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404
from rest_framework import serializers
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from listings.filters import FilterParams
from listings.models import GlassListing
from listings.serializers import clean_photo
from transactions.models import ExchangeRequest, Order

from .models import Donation, DonationPartner, Notification, PrescriptionProof, Report, Review, SavedSearch, Wishlist


def fail(message):
    raise serializers.ValidationError({'detail': message})


class Trust(APIView):
    """Seller rating and proof status for a listing; owners can upload proof."""
    def get_permissions(self):
        return [AllowAny()] if self.request.method == 'GET' else [IsAuthenticated()]

    def get(self, request, pk):
        listing = get_object_or_404(GlassListing, pk=pk, is_hidden=False)
        stats = Review.objects.filter(seller=listing.owner).aggregate(rating=Avg('rating'), count=Count('id'))
        proof = getattr(listing, 'proof', None)
        return Response({**stats, 'proof': proof.status if proof else None})

    def post(self, request, pk):
        listing = get_object_or_404(GlassListing, pk=pk, owner=request.user)
        photo = serializers.ImageField().run_validation(request.data.get('image'))
        PrescriptionProof.objects.update_or_create(
            listing=listing, defaults={'image': clean_photo(photo), 'status': 'pending'})
        return Response(status=201)


class Reports(APIView):
    def post(self, request):
        pk = serializers.IntegerField().run_validation(request.data.get('listing'))
        listing = get_object_or_404(GlassListing, pk=pk)
        if listing.owner_id == request.user.id:
            fail('You cannot report your own listing.')
        reason = serializers.CharField(max_length=300).run_validation(request.data.get('reason', ''))
        _, created = Report.objects.get_or_create(listing=listing, reporter=request.user, defaults={'reason': reason})
        if not created:
            fail('You have already reported this listing.')
        if Report.objects.filter(listing=listing, resolved=False).count() >= settings.REPORT_LIMIT:
            GlassListing.objects.filter(pk=pk).update(is_hidden=True)
        return Response(status=201)


class Reviews(APIView):
    def post(self, request):
        kind = request.data.get('kind')
        if kind not in ('order', 'exchange'):
            fail('Unknown transaction type.')
        model = Order if kind == 'order' else ExchangeRequest
        pk = serializers.IntegerField().run_validation(request.data.get('id'))
        deal = get_object_or_404(model, pk=pk, requester=request.user)
        if deal.status != 'completed':
            fail('You can review only after completion.')
        if Review.objects.filter(**{kind: deal}).exists():
            fail('You have already reviewed this.')
        rating = serializers.IntegerField(min_value=1, max_value=5).run_validation(request.data.get('rating'))
        comment = str(request.data.get('comment', ''))[:300]
        Review.objects.create(**{kind: deal}, seller=deal.listing.owner, rating=rating, comment=comment)
        return Response(status=201)


class SavedSearches(APIView):
    def get(self, request):
        return Response(list(SavedSearch.objects.filter(user=request.user).values('id', 'params', 'email')))

    def post(self, request):
        params = serializers.DictField(child=serializers.CharField()).run_validation(request.data.get('params'))
        params = {k: v for k, v in params.items() if k in FilterParams().fields and k != 'sort' and v}
        if not params:
            fail('Apply at least one filter before saving.')
        FilterParams(data=params).is_valid(raise_exception=True)
        if SavedSearch.objects.filter(user=request.user).count() >= 10:
            fail('You can save up to 10 searches.')
        SavedSearch.objects.get_or_create(user=request.user, params=params,
                                          defaults={'email': request.data.get('email') is True})
        return Response(status=201)

    def delete(self, request, pk):
        SavedSearch.objects.filter(user=request.user, pk=pk).delete()
        return Response(status=204)


class Notifications(APIView):
    def get(self, request):
        items = Notification.objects.filter(user=request.user)[:50]
        return Response([{'id': n.id, 'text': n.text, 'listing': n.listing_id, 'read': n.read} for n in items])

    def post(self, request):
        Notification.objects.filter(user=request.user).update(read=True)
        return Response(status=204)


class WishlistView(APIView):
    def get(self, request):
        items = Wishlist.objects.filter(user=request.user, listing__is_hidden=False).select_related('listing')
        return Response([{'listing': w.listing_id, 'title': w.listing.title, 'status': w.listing.status} for w in items])

    def post(self, request, pk):
        Wishlist.objects.get_or_create(user=request.user, listing=get_object_or_404(GlassListing, pk=pk, is_hidden=False))
        return Response(status=201)

    def delete(self, request, pk):
        Wishlist.objects.filter(user=request.user, listing_id=pk).delete()
        return Response(status=204)


class Partners(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        partners = DonationPartner.objects.filter(active=True).select_related('city')
        return Response([{'id': p.id, 'name': p.name, 'city': p.city.name, 'address': p.address} for p in partners])


class Donations(APIView):
    @transaction.atomic
    def post(self, request):
        pk = serializers.IntegerField().run_validation(request.data.get('listing'))
        partner_id = serializers.IntegerField().run_validation(request.data.get('partner'))
        partner = get_object_or_404(DonationPartner, pk=partner_id, active=True)
        mine = GlassListing.objects.filter(pk=pk, owner=request.user)
        if not mine.filter(status='available').update(status='donated'):
            fail('Only your own available listings can be donated.')
        Donation.objects.update_or_create(listing_id=pk, defaults={'partner': partner, 'status': 'pledged'})
        return Response(status=201)


class Impact(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        donations = Donation.objects.filter(status='received').count()
        passed_on = GlassListing.objects.filter(status__in=['sold', 'exchanged']).count()
        return Response({'reused': passed_on + donations, 'donations': donations,
                         'cities': GlassListing.objects.values('city').distinct().count()})
