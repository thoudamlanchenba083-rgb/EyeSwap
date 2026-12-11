from django.conf import settings
from django.db import models


class City(models.Model):
    name = models.CharField(max_length=80)
    state = models.CharField(max_length=80)
    lat = models.FloatField(null=True, blank=True)
    lng = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'cities'
        unique_together = ['name', 'state']

    def __str__(self):
        return f'{self.name}, {self.state}'


class UserProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    city = models.ForeignKey(City, on_delete=models.PROTECT)
    lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    lng = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    phone = models.CharField(max_length=15, blank=True)

    def __str__(self):
        return self.user.username
