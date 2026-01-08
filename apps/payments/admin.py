from django.contrib import admin
from .models import Payment, StripeWebhookEvent


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['payment_intent_id', 'user', 'booking', 'amount', 'status', 'created_at']
    list_filter = ['status', 'created_at', 'currency']
    search_fields = ['payment_intent_id', 'user__username', 'booking__id']
    readonly_fields = ['payment_intent_id', 'stripe_customer_id', 'receipt_url', 'created_at', 'updated_at']


@admin.register(StripeWebhookEvent)
class StripeWebhookEventAdmin(admin.ModelAdmin):
    list_display = ['event_id', 'event_type', 'processed', 'created_at']
    list_filter = ['processed', 'event_type', 'created_at']
    search_fields = ['event_id', 'event_type']
    readonly_fields = ['event_id', 'event_type', 'payload', 'created_at']
