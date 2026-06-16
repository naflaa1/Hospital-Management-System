from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.utils import timezone
from datetime import datetime

from doctors.models import Doctor, DoctorAvailability
from appointments.models import Appointment
from .utils import generate_30_minute_slots


def get_dynamic_slots(request):
    """
    Endpoint to fetch dynamic 30-minute appointment slots for a selected date.
    Filters out already booked/scheduled/in_consultation/completed appointments.
    """
    doctor_id = request.GET.get('doctor_id')
    date_str = request.GET.get('selected_date')  # Format: YYYY-MM-DD
    
    if not doctor_id or not date_str:
        return JsonResponse({'error': 'doctor_id and selected_date parameters are required'}, status=400)
        
    try:
        selected_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return JsonResponse({'error': 'Invalid date format. Use YYYY-MM-DD'}, status=400)
        
    doctor = get_object_or_404(Doctor, DOCTOR_ID=doctor_id)
    
    # Calculate the day of the week (0 = Monday, 6 = Sunday)
    day_of_week = selected_date.weekday()
    
    # Query DoctorAvailability for this doctor and day of the week
    availability = DoctorAvailability.objects.filter(
        doctor=doctor,
        day_of_week=day_of_week,
        is_available=True
    ).first()
    
    # If the doctor is not available for that specific day, return 'Doctor not available'
    if not availability:
        return JsonResponse({'message': 'Doctor not available'}, status=200)
        
    # Generate 30-minute time slots
    all_slots = generate_30_minute_slots(availability.start_time, availability.end_time)
    
    # Filter out slots already booked in the Appointment model
    booked_appointments = Appointment.objects.filter(
        DOCTOR_ID=doctor,
        appointment_date__date=selected_date,
        status__in=['scheduled', 'in_consultation', 'completed']
    )
    
    # Extract booked start times in local timezone
    booked_start_times = set()
    for appointment in booked_appointments:
        local_dt = timezone.localtime(appointment.appointment_date)
        booked_start_times.add(local_dt.time().replace(second=0, microsecond=0))
        
    available_slots = []
    for slot in all_slots:
        slot_start_time = slot['start'].replace(second=0, microsecond=0)
        if slot_start_time not in booked_start_times:
            available_slots.append({
                'start': slot['start'].strftime('%H:%M'),
                'end': slot['end'].strftime('%H:%M')
            })
            
    if not available_slots:
        return JsonResponse({'message': 'All slots booked for this date', 'slots': []}, status=200)
        
    return JsonResponse({
        'doctor_id': doctor.DOCTOR_ID,
        'date': date_str,
        'slots': available_slots
    })

