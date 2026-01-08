from django.contrib import admin
from .models import Service, Booking, TimeSlot


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'duration', 'price', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['customer', 'service', 'booking_date', 'status', 'is_paid', 'created_at']
    list_filter = ['status', 'is_paid', 'booking_date', 'created_at']
    search_fields = ['customer__username', 'service__name']
    readonly_fields = ['payment_intent_id', 'created_at', 'updated_at']


@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ['service', 'start_time', 'end_time', 'is_available']
    list_filter = ['is_available', 'service', 'start_time']
    search_fields = ['service__name']
