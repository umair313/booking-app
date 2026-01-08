# Booking App - Django Backend

A comprehensive Django-based booking application with Stripe payment integration and Celery for asynchronous task processing.

## Features

- **Booking System**: Complete booking management with services, time slots, and customer bookings
- **Stripe Integration**: Secure payment processing with Stripe
- **Celery Tasks**: Asynchronous task processing for emails and scheduled jobs
- **RESTful API**: Django REST Framework for API endpoints
- **PostgreSQL Database**: Robust data storage
- **Redis**: Caching and message broker for Celery
- **Docker Support**: Easy deployment with Docker and Docker Compose

## Tech Stack

- Django 5.0.1
- Django REST Framework
- PostgreSQL
- Redis
- Celery
- Stripe
- Docker & Docker Compose

## Project Structure

```
booking-app/
├── booking_project/          # Main Django project
│   ├── settings.py          # Project settings
│   ├── celery.py            # Celery configuration
│   ├── urls.py              # Main URL routing
│   └── wsgi.py              # WSGI application
├── apps/
│   ├── bookings/            # Bookings app
│   │   ├── models.py        # Service, Booking, TimeSlot models
│   │   ├── views.py         # API views
│   │   ├── serializers.py   # DRF serializers
│   │   ├── tasks.py         # Celery tasks
│   │   └── urls.py          # App URLs
│   └── payments/            # Payments app
│       ├── models.py        # Payment, StripeWebhookEvent models
│       ├── views.py         # Payment views
│       ├── stripe_utils.py  # Stripe integration utilities
│       └── urls.py          # Payment URLs
├── docker-compose.yml       # Docker services configuration
├── Dockerfile               # Docker image configuration
├── requirements.txt         # Python dependencies
└── manage.py                # Django management script
```

## Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (for containerized setup)
- Stripe account (for payment processing)

## Setup Instructions

### Option 1: Docker Setup (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd booking-app
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your configuration:
   - Add your Django SECRET_KEY
   - Add your Stripe API keys
   - Update other settings as needed

3. **Start services with Docker Compose**
   ```bash
   docker-compose up -d
   ```

4. **Create superuser**
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```

5. **Access the application**
   - API: http://localhost:8000
   - Admin: http://localhost:8000/admin

### Option 2: Local Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd booking-app
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create PostgreSQL database**
   ```bash
   createdb booking_db
   createuser booking_user
   ```

5. **Create environment file**
   ```bash
   cp .env.example .env
   ```
   Update the `.env` file with your configuration.

6. **Run migrations**
   ```bash
   python manage.py migrate
   ```

7. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

8. **Start Redis**
   ```bash
   redis-server
   ```

9. **Start Celery worker** (in a new terminal)
   ```bash
   celery -A booking_project worker -l info
   ```

10. **Start Celery beat** (in a new terminal)
    ```bash
    celery -A booking_project beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
    ```

11. **Run development server**
    ```bash
    python manage.py runserver
    ```

## API Endpoints

### Bookings

- `GET /api/bookings/services/` - List all services
- `GET /api/bookings/services/{id}/` - Get service details
- `GET /api/bookings/bookings/` - List user's bookings
- `POST /api/bookings/bookings/` - Create a booking
- `GET /api/bookings/bookings/{id}/` - Get booking details
- `POST /api/bookings/bookings/{id}/cancel/` - Cancel a booking
- `GET /api/bookings/bookings/upcoming/` - Get upcoming bookings
- `GET /api/bookings/timeslots/` - List available time slots

### Payments

- `GET /api/payments/config/` - Get Stripe public key
- `POST /api/payments/payments/create_intent/` - Create payment intent
- `POST /api/payments/payments/confirm/` - Confirm payment
- `POST /api/payments/payments/refund/` - Refund payment
- `GET /api/payments/payments/` - List user's payments
- `POST /api/payments/webhook/` - Stripe webhook endpoint

## Stripe Integration

### Setup Stripe

1. Create a Stripe account at https://stripe.com
2. Get your API keys from the Stripe Dashboard
3. Add keys to `.env`:
   ```
   STRIPE_PUBLIC_KEY=pk_test_...
   STRIPE_SECRET_KEY=sk_test_...
   STRIPE_WEBHOOK_SECRET=whsec_...
   ```

### Webhook Configuration

1. Install Stripe CLI: https://stripe.com/docs/stripe-cli
2. Forward webhooks to your local server:
   ```bash
   stripe listen --forward-to localhost:8000/api/payments/webhook/
   ```
3. Update `STRIPE_WEBHOOK_SECRET` in `.env` with the webhook signing secret

## Celery Tasks

The application includes several Celery tasks:

- **send_booking_confirmation_email**: Sends confirmation email after booking
- **send_booking_reminder_email**: Sends reminder 24 hours before booking
- **cleanup_expired_timeslots**: Cleans up expired time slots
- **check_upcoming_bookings**: Checks and sends reminders for upcoming bookings

### Scheduling Periodic Tasks

Use Django admin to schedule periodic tasks:
1. Go to http://localhost:8000/admin
2. Navigate to "Periodic Tasks"
3. Add tasks with desired schedules

## Development

### Running Tests

```bash
pytest
```

### Code Quality

```bash
# Format code
black .

# Sort imports
isort .

# Lint code
flake8
```

### Making Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

## Environment Variables

Key environment variables (see `.env.example` for full list):

- `SECRET_KEY`: Django secret key
- `DEBUG`: Debug mode (True/False)
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`: Database credentials
- `STRIPE_PUBLIC_KEY`, `STRIPE_SECRET_KEY`: Stripe API keys
- `CELERY_BROKER_URL`: Redis URL for Celery
- `EMAIL_HOST`, `EMAIL_PORT`: Email configuration

## Docker Commands

```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f

# Rebuild containers
docker-compose build

# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Collect static files
docker-compose exec web python manage.py collectstatic
```

## Troubleshooting

### Database Connection Issues

Ensure PostgreSQL is running and credentials in `.env` are correct.

### Celery Not Processing Tasks

Check Redis connection and ensure Celery worker and beat are running.

### Stripe Webhook Errors

Verify webhook secret is correct and webhook endpoint is accessible.

## License

This project is licensed under the terms specified in the LICENSE file.

## Support

For issues and questions, please open an issue on the repository.
