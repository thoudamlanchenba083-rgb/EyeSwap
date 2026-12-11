from django.contrib import admin

from .models import City, UserProfile

admin.site.register([City, UserProfile])
