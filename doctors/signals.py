from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import WeeklyAvailability
from appointments.utils import sync_doctor_slots

@receiver(post_save, sender=WeeklyAvailability)
def handle_weekly_availability_save(sender, instance, **kwargs):
    """Sync doctor slots when a WeeklyAvailability rule is created or modified."""
    sync_doctor_slots(instance.doctor)

@receiver(post_delete, sender=WeeklyAvailability)
def handle_weekly_availability_delete(sender, instance, **kwargs):
    """Sync doctor slots when a WeeklyAvailability rule is deleted."""
    sync_doctor_slots(instance.doctor)
