from django.contrib import admin

from .models import GlassListing, ListingImage, Prescription

admin.site.register([GlassListing, Prescription, ListingImage])
