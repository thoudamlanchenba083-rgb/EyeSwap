from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.db import models

# Outside MEDIA_ROOT, so prescription papers never get a public link.
private = FileSystemStorage(location=settings.BASE_DIR / 'private')


class Report(models.Model):
    listing = models.ForeignKey('listings.GlassListing', on_delete=models.CASCADE)
    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    reason = models.CharField(max_length=300)
    resolved = models.BooleanField(default=False)

    class Meta:
        unique_together = ['listing', 'reporter']


class PrescriptionProof(models.Model):
    listing = models.OneToOneField('listings.GlassListing', on_delete=models.CASCADE, related_name='proof')
    image = models.ImageField(storage=private, upload_to='proofs/')
    status = models.CharField(max_length=10, default='pending',
                              choices=[('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected')])


class Review(models.Model):
    order = models.OneToOneField('transactions.Order', null=True, blank=True, on_delete=models.CASCADE)
    exchange = models.OneToOneField('transactions.ExchangeRequest', null=True, blank=True, on_delete=models.CASCADE)
    seller = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField()
    comment = models.CharField(max_length=300, blank=True)


class SavedSearch(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    params = models.JSONField()
    email = models.BooleanField(default=False)


class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    listing = models.ForeignKey('listings.GlassListing', on_delete=models.CASCADE)
    text = models.CharField(max_length=200)
    read = models.BooleanField(default=False)

    class Meta:
        ordering = ['-id']


class Wishlist(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    listing = models.ForeignKey('listings.GlassListing', on_delete=models.CASCADE)

    class Meta:
        unique_together = ['user', 'listing']


class PrescriptionReminder(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    due_on = models.DateField()


class DonationPartner(models.Model):
    name = models.CharField(max_length=120)
    city = models.ForeignKey('accounts.City', on_delete=models.PROTECT)
    address = models.CharField(max_length=250)
    active = models.BooleanField(default=True)

    def __str__(self):
        return f'{self.name}, {self.city.name}'


class Donation(models.Model):
    listing = models.OneToOneField('listings.GlassListing', on_delete=models.CASCADE, related_name='donation')
    partner = models.ForeignKey(DonationPartner, on_delete=models.PROTECT)
    status = models.CharField(max_length=10, default='pledged',
                              choices=[('pledged', 'Pledged'), ('received', 'Received'), ('cancelled', 'Cancelled')])
