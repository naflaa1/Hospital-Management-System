from datetime import datetime, timedelta, time

def generate_30_minute_slots(start_time, end_time):
    """
    Generates time slots of 30-minute duration between start_time and end_time.
    start_time and end_time are datetime.time objects.
    """
    slots = []
    # Use a dummy date since time objects do not support arithmetic with timedelta
    dummy_date = datetime.today().date()
    current_dt = datetime.combine(dummy_date, start_time)
    end_dt = datetime.combine(dummy_date, end_time)
    
    while current_dt + timedelta(minutes=30) <= end_dt:
        next_dt = current_dt + timedelta(minutes=30)
        slots.append({
            'start': current_dt.time(),
            'end': next_dt.time()
        })
        current_dt = next_dt
        
    return slots


def sync_doctor_slots(doctor):
    """
    Safely updates/recreates the future Schedule slots for a doctor for the next 30 days
    based on their current WeeklyAvailability settings.
    Preserves any slots that have already been booked.
    """
    from django.db import transaction
    from django.utils import timezone
    from doctors.models import WeeklyAvailability
    from .models import Schedule
    
    today = timezone.localdate()
    end_date = today + timedelta(days=30)
    
    with transaction.atomic():
        # 1. Fetch all future booked slots for this doctor to preserve them
        booked_slots = set(
            Schedule.objects.filter(
                DOCTOR_ID=doctor,
                available_date__range=(today, end_date),
                is_booked=True
            ).values_list('available_date', 'start_time', 'end_time')
        )
        
        # 2. Delete all future unbooked slots for this doctor
        Schedule.objects.filter(
            DOCTOR_ID=doctor,
            available_date__range=(today, end_date),
            is_booked=False
        ).delete()
        
        # 3. Fetch all weekly availabilities for this doctor
        availabilities = WeeklyAvailability.objects.filter(doctor=doctor)
        
        # 4. Generate new slots
        new_slots = []
        # Keep track of generated slot keys to avoid duplicates in the same sync run
        generated_keys = set()
        
        for day_offset in range(31): # 0 to 30 days (next 30 days)
            target_date = today + timedelta(days=day_offset)
            weekday_name = target_date.strftime('%A').lower() # 'monday', 'tuesday', etc.
            
            # Find all weekly availabilities that apply to this weekday
            for avail in availabilities:
                if getattr(avail, weekday_name, False):
                    # Generate 30-minute increments for this shift
                    time_slots = generate_30_minute_slots(avail.start_time, avail.end_time)
                    for slot in time_slots:
                        slot_start = slot['start']
                        slot_end = slot['end']
                        
                        slot_key = (target_date, slot_start, slot_end)
                        
                        # Only create if it doesn't duplicate a booked slot or another newly generated slot
                        if slot_key not in booked_slots and slot_key not in generated_keys:
                            new_slots.append(
                                Schedule(
                                    DOCTOR_ID=doctor,
                                    available_date=target_date,
                                    start_time=slot_start,
                                    end_time=slot_end,
                                    is_booked=False
                                )
                            )
                            generated_keys.add(slot_key)
                            
        # 5. Bulk create all generated slots
        if new_slots:
            Schedule.objects.bulk_create(new_slots)
            
        return len(new_slots)

