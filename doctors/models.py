"""doctors app models."""
from django.db import models
from accounts.models import Login


class Doctor(models.Model):
    APPROVAL_STATUS = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    DOCTOR_ID = models.AutoField(primary_key=True)
    LOGIN_ID = models.OneToOneField(Login, on_delete=models.CASCADE, related_name='doctor')
    doctor_name = models.CharField(max_length=50)
    department = models.CharField(max_length=50)
    specialization = models.CharField(max_length=100)
    registration_number = models.CharField(max_length=50, blank=True)
    consultation_fee = models.IntegerField(default=500)
    approval_status = models.CharField(max_length=10, choices=APPROVAL_STATUS, default='pending')
    experience = models.PositiveIntegerField(default=0)
    bio = models.TextField(blank=True)
    rating = models.FloatField(default=0.0)
    rejection_reason = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'doctor'
        ordering = ['-created_at']

    def __str__(self):
        return f"Dr. {self.doctor_name}"

    @property
    def is_approved(self):
        return self.approval_status == 'approved'


class DoctorAvailability(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='availabilities', db_column='doctor_id')
    day_of_week = models.IntegerField(help_text="0 for Monday, 6 for Sunday")
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_available = models.BooleanField(default=True)

    class Meta:
        db_table = 'doctor_availability'
        unique_together = ('doctor', 'day_of_week', 'start_time', 'end_time')

    def __str__(self):
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        day_name = days[self.day_of_week] if 0 <= self.day_of_week <= 6 else str(self.day_of_week)
        status = "Available" if self.is_available else "Not Available"
        return f"Dr. {self.doctor.doctor_name} - {day_name} ({self.start_time} - {self.end_time}) [{status}]"


class WeeklyAvailability(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='weekly_availabilities')
    
    # Weekday flags
    monday = models.BooleanField(default=False)
    tuesday = models.BooleanField(default=False)
    wednesday = models.BooleanField(default=False)
    thursday = models.BooleanField(default=False)
    friday = models.BooleanField(default=False)
    saturday = models.BooleanField(default=False)
    sunday = models.BooleanField(default=False)
    
    start_time = models.TimeField()
    end_time = models.TimeField()

    class Meta:
        db_table = 'weekly_availability'
        verbose_name = 'Weekly Availability'
        verbose_name_plural = 'Weekly Availabilities'

    def __str__(self):
        days = []
        if self.monday: days.append("Mon")
        if self.tuesday: days.append("Tue")
        if self.wednesday: days.append("Wed")
        if self.thursday: days.append("Thu")
        if self.friday: days.append("Fri")
        if self.saturday: days.append("Sat")
        if self.sunday: days.append("Sun")
        days_str = ", ".join(days) if days else "No days"
        return f"Dr. {self.doctor.doctor_name} | {days_str} | {self.start_time.strftime('%I:%M %p')} - {self.end_time.strftime('%I:%M %p')}"


