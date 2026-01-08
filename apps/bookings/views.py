from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.utils import timezone
from .models import Service, Booking, TimeSlot
from .serializers import (
    ServiceSerializer,
    BookingSerializer,
    BookingCreateSerializer,
    TimeSlotSerializer
)


class ServiceViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing services."""
    queryset = Service.objects.filter(is_active=True)
    serializer_class = ServiceSerializer
    permission_classes = [AllowAny]


class BookingViewSet(viewsets.ModelViewSet):
    """ViewSet for managing bookings."""
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Booking.objects.filter(customer=self.request.user)

    def get_serializer_class(self):
        if self.action == 'create':
            return BookingCreateSerializer
        return BookingSerializer

    def perform_create(self, serializer):
        serializer.save(customer=self.request.user)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel a booking."""
        booking = self.get_object()
        if booking.status in ['cancelled', 'completed']:
            return Response(
                {'error': 'Cannot cancel this booking'},
                status=status.HTTP_400_BAD_REQUEST
            )
        booking.status = 'cancelled'
        booking.save()
        return Response({'status': 'Booking cancelled'})

    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        """Get upcoming bookings."""
        upcoming_bookings = self.get_queryset().filter(
            booking_date__gte=timezone.now(),
            status__in=['pending', 'confirmed']
        )
        serializer = self.get_serializer(upcoming_bookings, many=True)
        return Response(serializer.data)


class TimeSlotViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing available time slots."""
    serializer_class = TimeSlotSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = TimeSlot.objects.filter(
            is_available=True,
            start_time__gte=timezone.now()
        )
        service_id = self.request.query_params.get('service', None)
        if service_id:
            queryset = queryset.filter(service_id=service_id)
        return queryset
