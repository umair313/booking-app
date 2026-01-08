from rest_framework import viewsets, status
from rest_framework.decorators import api_view, action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse, HttpResponse
from django.conf import settings
import stripe
import json

from .models import Payment, StripeWebhookEvent
from .serializers import (
    PaymentSerializer,
    CreatePaymentIntentSerializer,
    RefundSerializer
)
from .stripe_utils import (
    create_payment_intent,
    confirm_payment,
    refund_payment,
    handle_webhook_event
)
from apps.bookings.models import Booking


class PaymentViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing payments."""
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Payment.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'])
    def create_intent(self, request):
        """Create a payment intent for a booking."""
        serializer = CreatePaymentIntentSerializer(data=request.data)
        if serializer.is_valid():
            booking_id = serializer.validated_data['booking_id']
            try:
                booking = Booking.objects.get(
                    id=booking_id,
                    customer=request.user
                )

                if booking.is_paid:
                    return Response(
                        {'error': 'Booking is already paid'},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                result = create_payment_intent(booking, request.user)
                return Response(result, status=status.HTTP_201_CREATED)

            except Booking.DoesNotExist:
                return Response(
                    {'error': 'Booking not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
            except Exception as e:
                return Response(
                    {'error': str(e)},
                    status=status.HTTP_400_BAD_REQUEST
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def confirm(self, request):
        """Confirm a payment."""
        payment_intent_id = request.data.get('payment_intent_id')
        if not payment_intent_id:
            return Response(
                {'error': 'payment_intent_id is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            success = confirm_payment(payment_intent_id)
            if success:
                return Response({'status': 'Payment confirmed'})
            else:
                return Response(
                    {'error': 'Payment confirmation failed'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=False, methods=['post'])
    def refund(self, request):
        """Refund a payment."""
        serializer = RefundSerializer(data=request.data)
        if serializer.is_valid():
            payment_intent_id = serializer.validated_data['payment_intent_id']
            amount = serializer.validated_data.get('amount')

            try:
                # Check if user owns this payment
                payment = Payment.objects.get(
                    payment_intent_id=payment_intent_id,
                    user=request.user
                )

                success = refund_payment(payment_intent_id, amount)
                if success:
                    return Response({'status': 'Payment refunded'})
                else:
                    return Response(
                        {'error': 'Refund failed'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
            except Payment.DoesNotExist:
                return Response(
                    {'error': 'Payment not found'},
                    status=status.HTTP_404_NOT_FOUND
                )
            except Exception as e:
                return Response(
                    {'error': str(e)},
                    status=status.HTTP_400_BAD_REQUEST
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@csrf_exempt
@api_view(['POST'])
def stripe_webhook(request):
    """Handle Stripe webhook events."""
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    webhook_secret = settings.STRIPE_WEBHOOK_SECRET

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, webhook_secret
        )
    except ValueError:
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError:
        return HttpResponse(status=400)

    # Store webhook event
    webhook_event, created = StripeWebhookEvent.objects.get_or_create(
        event_id=event['id'],
        defaults={
            'event_type': event['type'],
            'payload': event,
        }
    )

    if not created:
        # Event already processed
        return HttpResponse(status=200)

    # Handle the event
    try:
        handle_webhook_event(event)
        webhook_event.processed = True
        webhook_event.save()
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

    return HttpResponse(status=200)


@api_view(['GET'])
def stripe_config(request):
    """Return Stripe publishable key."""
    return Response({
        'publicKey': settings.STRIPE_PUBLIC_KEY
    })
