from django.conf import settings
from django.db import models


def choices(*values):
    return [(v, v.replace('_', ' ').capitalize()) for v in values]


class GlassListing(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='listings')
    city = models.ForeignKey('accounts.City', on_delete=models.PROTECT)
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True, max_length=1000)
    listing_type = models.CharField(max_length=10, choices=choices('sell', 'exchange', 'free'))
    price = models.PositiveIntegerField(default=0)
    frame_type = models.CharField(max_length=10, choices=choices('full_rim', 'half_rim', 'rimless'))
    lens_type = models.CharField(max_length=15, choices=choices('single_vision', 'bifocal', 'progressive'))
    condition = models.CharField(max_length=10, choices=choices('like_new', 'good', 'fair'))
    pd = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    status = models.CharField(max_length=10, choices=choices('available', 'reserved', 'sold', 'exchanged', 'donated'), default='available', db_index=True)
    is_hidden = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class Prescription(models.Model):
    listing = models.ForeignKey(GlassListing, on_delete=models.CASCADE, related_name='prescriptions')
    eye = models.CharField(max_length=1, choices=[('R', 'Right'), ('L', 'Left')])
    sph = models.DecimalField(max_digits=4, decimal_places=2, db_index=True)
    cyl = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    axis = models.PositiveSmallIntegerField(null=True, blank=True)
    add = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)

    class Meta:
        unique_together = ['listing', 'eye']


class ListingImage(models.Model):
    listing = models.ForeignKey(GlassListing, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='listings/')
