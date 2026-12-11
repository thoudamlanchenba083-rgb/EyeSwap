from django.conf import settings
from django.db import models


class Base(models.Model):
    listing = models.ForeignKey('listings.GlassListing', on_delete=models.CASCADE, related_name='%(class)ss')
    requester = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='%(class)ss')
    status = models.CharField(max_length=12, default='pending')
    message = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True
        ordering = ['-created_at']


class ExchangeRequest(Base):
    offered = models.ForeignKey('listings.GlassListing', on_delete=models.CASCADE, related_name='offers')
    counter_note = models.CharField(max_length=300, blank=True)


class Order(Base):
    pass
