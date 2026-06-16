from django.contrib import admin
from .models import Doctor, DoctorAvailability, WeeklyAvailability


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('DOCTOR_ID', 'doctor_name', 'department', 'specialization', 'consultation_fee', 'approval_status','experience', 'rating')
    list_filter = ('approval_status', 'department')
    search_fields = ('doctor_name', 'specialization')


@admin.register(DoctorAvailability)
class DoctorAvailabilityAdmin(admin.ModelAdmin):
    list_display = ('id', 'doctor', 'day_of_week', 'start_time', 'end_time', 'is_available')
    list_filter = ('day_of_week', 'is_available')
    search_fields = ('doctor__doctor_name',)


@admin.register(WeeklyAvailability)
class WeeklyAvailabilityAdmin(admin.ModelAdmin):
    list_display = ('id', 'doctor', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday', 'start_time', 'end_time')
    list_filter = ('doctor', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')
    search_fields = ('doctor__doctor_name',)


