from datetime import timedelta

from django.core.mail import send_mail
from django.core.management.base import BaseCommand
from django.utils import timezone

from engagement.models import PrescriptionReminder


class Command(BaseCommand):
    help = 'Email yearly prescription reminders. Run once a day.'

    def handle(self, *args, **options):
        today = timezone.localdate()
        due = PrescriptionReminder.objects.filter(due_on__lte=today, user__is_active=True).exclude(user__email='')
        for reminder in due.select_related('user'):
            send_mail('Prescription changed?', 'Prescription changed? List your old glasses on GlassSwap.',
                      None, [reminder.user.email])
            reminder.due_on = today + timedelta(days=365)
            reminder.save()
            self.stdout.write(f'Reminded {reminder.user.username}')
