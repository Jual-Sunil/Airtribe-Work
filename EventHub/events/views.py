from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Event, Reservation
from .serializers import EventSerializer, ReservationSerializer


class EventViewSet(viewsets.ModelViewSet):
    """CRUD API for events, supporting filtering by status and venue."""

    serializer_class = EventSerializer

    def get_queryset(self):
        """Return events filtered by optional status and venue query params."""
        queryset = Event.objects.all()

        status_param = self.request.query_params.get("status")
        venue_param = self.request.query_params.get("venue")

        if status_param:
            queryset = queryset.filter(status=status_param)

        if venue_param:
            queryset = queryset.filter(venue__icontains=venue_param)

        return queryset


class ReservationViewSet(viewsets.ModelViewSet):
    """CRUD API for reservations, supporting filtering by event and cancellation."""

    serializer_class = ReservationSerializer

    def get_queryset(self):
        """Return reservations filtered by optional event_id query param."""
        queryset = Reservation.objects.all()

        event_id = self.request.query_params.get("event_id")

        if event_id:
            queryset = queryset.filter(event_id=event_id)

        return queryset

    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        """Cancel a reservation and restore its seats to the event."""
        reservation = self.get_object()

        if reservation.status == "cancelled":
            return Response(
                {"error": "Already cancelled."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        event = reservation.event
        event.available_seats += reservation.seats_reserved
        event.save()

        reservation.status = "cancelled"
        reservation.save()

        serializer = self.get_serializer(reservation)
        return Response(serializer.data)