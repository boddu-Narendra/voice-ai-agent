def check_availability(doctor, date):
    """
    Check available slots for a doctor on a date.
    Returns list of available times.
    """
    # Mock implementation
    available_slots = ["10:00 AM", "2:00 PM", "4:00 PM"]
    return available_slots

def book_appointment(patient_id, doctor, date, time):
    """
    Book an appointment.
    Returns booking details.
    """
    # Mock implementation
    booking = {
        "id": 12345,
        "patient_id": patient_id,
        "doctor": doctor,
        "date": date,
        "time": time,
        "status": "confirmed"
    }
    return booking

def cancel_appointment(appointment_id):
    """
    Cancel an appointment.
    Returns status.
    """
    # Mock
    return {"status": "cancelled"}

def reschedule_appointment(appointment_id, new_date, new_time):
    """
    Reschedule an appointment.
    Returns updated booking.
    """
    # Mock
    return {
        "id": appointment_id,
        "date": new_date,
        "time": new_time,
        "status": "rescheduled"
    }