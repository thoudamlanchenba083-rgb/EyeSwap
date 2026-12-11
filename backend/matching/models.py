from django.conf import settings
from django.db import models


class MyPrescription(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='my_eyes')
    eye = models.CharField(max_length=1, choices=[('R', 'Right'), ('L', 'Left')])
    sph = models.DecimalField(max_digits=4, decimal_places=2)
    cyl = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    axis = models.PositiveSmallIntegerField(null=True, blank=True)
    add = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)

    class Meta:
        unique_together = ['user', 'eye']
