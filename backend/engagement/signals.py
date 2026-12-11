from datetime import timedelta

from django.core.mail import send_mail
from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

from listings.filters import filter_listings
from listings.models import GlassListing
from matching.models import MyPrescription

from .models import Notification, PrescriptionReminder, SavedSearch


def check_saved_searches(listing):
    done = set()
    for search in SavedSearch.objects.exclude(user=listing.owner).select_related('user'):
        user = search.user
        if user.id in done or not filter_listings(search.params, user).filter(pk=listing.pk).exists():
            continue
        done.add(user.id)  # one notification per person, even with several searches
        text = f'New pair matches your saved search: {listing.title}'
        Notification.objects.create(user=user, listing=listing, text=text)
        if search.email and user.email:
            send_mail('GlassSwap: new match', text, None, [user.email], fail_silently=True)


@receiver(post_save, sender=GlassListing)
def listing_created(sender, instance, created, **kwargs):
    if created:
        # wait until the prescriptions are saved too
        transaction.on_commit(lambda: check_saved_searches(instance), robust=True)


@receiver(post_save, sender=MyPrescription)
def prescription_saved(sender, instance, **kwargs):
    due = timezone.localdate() + timedelta(days=365)
    PrescriptionReminder.objects.update_or_create(user=instance.user, defaults={'due_on': due})
