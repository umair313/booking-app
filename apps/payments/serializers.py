from rest_framework import serializers
from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    booking_id = serializers.IntegerField(source='booking.id', read_only=True)
    service_name = serializers.CharField(source='booking.service.name', read_only=True)

    class Meta:
        model = Payment
        fields = [
            'id', 'booking', 'booking_id', 'service_name', 'user',
            'payment_intent_id', 'amount', 'currency', 'status',
            'payment_method', 'receipt_url', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'user', 'payment_intent_id', 'status',
            'payment_method', 'receipt_url', 'created_at', 'updated_at'
        ]


class CreatePaymentIntentSerializer(serializers.Serializer):
    booking_id = serializers.IntegerField()


class RefundSerializer(serializers.Serializer):
    payment_intent_id = serializers.CharField()
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
