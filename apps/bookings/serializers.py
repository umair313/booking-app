from rest_framework import serializers
from .models import Service, Booking, TimeSlot
from django.contrib.auth.models import User


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ['id', 'name', 'description', 'duration', 'price', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class TimeSlotSerializer(serializers.ModelSerializer):
    service_name = serializers.CharField(source='service.name', read_only=True)

    class Meta:
        model = TimeSlot
        fields = ['id', 'service', 'service_name', 'start_time', 'end_time', 'is_available']
        read_only_fields = ['id']


class BookingSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.username', read_only=True)
    service_name = serializers.CharField(source='service.name', read_only=True)

    class Meta:
        model = Booking
        fields = [
            'id', 'customer', 'customer_name', 'service', 'service_name',
            'booking_date', 'status', 'notes', 'total_price', 'is_paid',
            'payment_intent_id', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'customer', 'total_price', 'is_paid', 'payment_intent_id', 'created_at', 'updated_at']

    def validate_booking_date(self, value):
        from django.utils import timezone
        if value < timezone.now():
            raise serializers.ValidationError("Booking date cannot be in the past.")
        return value


class BookingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ['service', 'booking_date', 'notes']

    def validate_booking_date(self, value):
        from django.utils import timezone
        if value < timezone.now():
            raise serializers.ValidationError("Booking date cannot be in the past.")
        return value
