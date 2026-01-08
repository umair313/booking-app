from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from .models import Booking


@shared_task
def send_booking_confirmation_email(booking_id):
    """Send booking confirmation email to customer."""
    try:
        booking = Booking.objects.get(id=booking_id)
        subject = f'Booking Confirmation - {booking.service.name}'
        message = f"""
        Hello {booking.customer.username},

        Your booking has been confirmed!

        Service: {booking.service.name}
        Date: {booking.booking_date.strftime('%Y-%m-%d %H:%M')}
        Price: ${booking.total_price}

        Thank you for choosing our service!
        """
        send_mail(
            subject,
            message,
            settings.EMAIL_HOST_USER,
            [booking.customer.email],
            fail_silently=False,
        )
        return f"Confirmation email sent for booking {booking_id}"
    except Booking.DoesNotExist:
        return f"Booking {booking_id} not found"


@shared_task
def send_booking_reminder_email(booking_id):
    """Send reminder email 24 hours before booking."""
    try:
        booking = Booking.objects.get(id=booking_id)
        if booking.status not in ['confirmed', 'pending']:
            return f"Booking {booking_id} is {booking.status}, no reminder sent"

        subject = f'Reminder: Upcoming Booking - {booking.service.name}'
        message = f"""
        Hello {booking.customer.username},

        This is a reminder of your upcoming booking:

        Service: {booking.service.name}
        Date: {booking.booking_date.strftime('%Y-%m-%d %H:%M')}

        We look forward to seeing you!
        """
        send_mail(
            subject,
            message,
            settings.EMAIL_HOST_USER,
            [booking.customer.email],
            fail_silently=False,
        )
        return f"Reminder email sent for booking {booking_id}"
    except Booking.DoesNotExist:
        return f"Booking {booking_id} not found"


@shared_task
def cleanup_expired_timeslots():
    """Clean up expired time slots."""
    from .models import TimeSlot
    expired_slots = TimeSlot.objects.filter(
        end_time__lt=timezone.now(),
        is_available=True
    )
    count = expired_slots.count()
    expired_slots.update(is_available=False)
    return f"Cleaned up {count} expired time slots"


@shared_task
def check_upcoming_bookings():
    """Check for upcoming bookings and send reminders."""
    from datetime import timedelta
    reminder_time = timezone.now() + timedelta(hours=24)
    upcoming_bookings = Booking.objects.filter(
        booking_date__gte=timezone.now(),
        booking_date__lte=reminder_time,
        status__in=['confirmed', 'pending']
    )

    for booking in upcoming_bookings:
        send_booking_reminder_email.delay(booking.id)

    return f"Scheduled reminders for {upcoming_bookings.count()} bookings"
