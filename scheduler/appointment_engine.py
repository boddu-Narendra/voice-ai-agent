# Mock database for appointments
booked_slots = {}  # key: "doctor_date_time", value: True

def check_slot_availability(doctor, date, time):
    """
    Check if a slot is available.
    """
    key = f"{doctor}_{date}_{time}"
    return key not in booked_slots

def book_slot(doctor, date, time):
    """
    Book a slot if available.
    Returns True if booked, False if conflict.
    """
    key = f"{doctor}_{date}_{time}"
    if key in booked_slots:
        return False
    booked_slots[key] = True
    return True

def cancel_slot(doctor, date, time):
    """
    Cancel a slot.
    """
    key = f"{doctor}_{date}_{time}"
    if key in booked_slots:
        del booked_slots[key]
        return True
    return False

def get_available_slots(doctor, date):
    """
    Get all available slots for a doctor on a date.
    Mock: assume slots 9-17, 1 hour each.
    """
    all_slots = [f"{h}:00" for h in range(9, 18)]
    available = []
    for slot in all_slots:
        if check_slot_availability(doctor, date, slot):
            available.append(slot)
    return available