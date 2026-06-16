from django.core.management.base import BaseCommand
from doctors.models import Doctor
from appointments.utils import sync_doctor_slots

class Command(BaseCommand):
    help = 'Populates doctor schedule slots for the next 30 days based on their weekly availability.'

    def handle(self, *args, **options):
        self.stdout.write("Generating rolling doctor slots...")
        approved_doctors = Doctor.objects.filter(approval_status='approved')
        total_created = 0
        for doctor in approved_doctors:
            created_count = sync_doctor_slots(doctor)
            self.stdout.write(f"Synced Dr. {doctor.doctor_name}: Generated {created_count} future slots.")
            total_created += created_count
        self.stdout.write(self.style.SUCCESS(f"Successfully generated/synced {total_created} slots across all doctors!"))
