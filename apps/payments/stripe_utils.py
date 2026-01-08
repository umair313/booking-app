import stripe
from django.conf import settings
from .models import Payment

stripe.api_key = settings.STRIPE_SECRET_KEY


def create_payment_intent(booking, user):
    """Create a Stripe payment intent for a booking."""
    try:
        # Create or retrieve Stripe customer
        customer = None
        if hasattr(user, 'stripe_customer_id'):
            customer = user.stripe_customer_id
        else:
            stripe_customer = stripe.Customer.create(
                email=user.email,
                name=user.username,
            )
            customer = stripe_customer.id

        # Create payment intent
        intent = stripe.PaymentIntent.create(
            amount=int(booking.total_price * 100),  # Amount in cents
            currency='usd',
            customer=customer,
            metadata={
                'booking_id': booking.id,
                'user_id': user.id,
                'service': booking.service.name,
            },
            automatic_payment_methods={
                'enabled': True,
            },
        )

        # Create payment record
        payment = Payment.objects.create(
            booking=booking,
            user=user,
            payment_intent_id=intent.id,
            amount=booking.total_price,
            currency='usd',
            status='pending',
            stripe_customer_id=customer,
        )

        return {
            'client_secret': intent.client_secret,
            'payment_intent_id': intent.id,
            'payment_id': payment.id,
        }
    except stripe.error.StripeError as e:
        raise Exception(f"Stripe error: {str(e)}")


def confirm_payment(payment_intent_id):
    """Confirm a payment and update booking status."""
    try:
        intent = stripe.PaymentIntent.retrieve(payment_intent_id)
        payment = Payment.objects.get(payment_intent_id=payment_intent_id)

        if intent.status == 'succeeded':
            payment.status = 'succeeded'
            payment.receipt_url = intent.charges.data[0].receipt_url if intent.charges.data else None
            payment.save()

            # Update booking
            booking = payment.booking
            booking.is_paid = True
            booking.payment_intent_id = payment_intent_id
            booking.status = 'confirmed'
            booking.save()

            # Send confirmation email
            from apps.bookings.tasks import send_booking_confirmation_email
            send_booking_confirmation_email.delay(booking.id)

            return True
        return False
    except Payment.DoesNotExist:
        raise Exception("Payment not found")
    except stripe.error.StripeError as e:
        raise Exception(f"Stripe error: {str(e)}")


def refund_payment(payment_intent_id, amount=None):
    """Refund a payment."""
    try:
        payment = Payment.objects.get(payment_intent_id=payment_intent_id)

        refund_data = {'payment_intent': payment_intent_id}
        if amount:
            refund_data['amount'] = int(amount * 100)  # Amount in cents

        refund = stripe.Refund.create(**refund_data)

        if refund.status == 'succeeded':
            payment.status = 'refunded'
            payment.save()

            # Update booking
            booking = payment.booking
            booking.is_paid = False
            booking.status = 'cancelled'
            booking.save()

            return True
        return False
    except Payment.DoesNotExist:
        raise Exception("Payment not found")
    except stripe.error.StripeError as e:
        raise Exception(f"Stripe error: {str(e)}")


def handle_webhook_event(event):
    """Handle Stripe webhook events."""
    event_type = event['type']
    event_data = event['data']['object']

    if event_type == 'payment_intent.succeeded':
        payment_intent_id = event_data['id']
        confirm_payment(payment_intent_id)
    elif event_type == 'payment_intent.payment_failed':
        payment_intent_id = event_data['id']
        try:
            payment = Payment.objects.get(payment_intent_id=payment_intent_id)
            payment.status = 'failed'
            payment.save()
        except Payment.DoesNotExist:
            pass
    elif event_type == 'charge.refunded':
        payment_intent_id = event_data['payment_intent']
        try:
            payment = Payment.objects.get(payment_intent_id=payment_intent_id)
            payment.status = 'refunded'
            payment.save()
        except Payment.DoesNotExist:
            pass

    return True
