from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Event, Reservation


def make_event(**overrides):
    """Create and return an Event with sensible defaults."""
    defaults = {
        "title": "PyCon India 2025",
        "venue": "NIMHANS Convention Centre, Bangalore",
        "date": "2025-09-20",
        "total_seats": 500,
        "available_seats": 500,
        "status": "upcoming",
    }
    defaults.update(overrides)
    return Event.objects.create(**defaults)


class EventViewSetTests(APITestCase):
    """Tests for event creation, listing, and filtering."""

    def test_create_event(self):
        """POST /events/ creates a new event."""
        payload = {
            "title": "PyCon India 2025",
            "venue": "NIMHANS Convention Centre, Bangalore",
            "date": "2025-09-20",
            "total_seats": 500,
            "available_seats": 500,
            "status": "upcoming",
        }
        response = self.client.post(reverse("event-list"), payload)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Event.objects.count(), 1)

    def test_retrieve_event_list(self):
        """GET /events/ returns all events."""
        make_event(title="Event A")
        make_event(title="Event B", venue="Mumbai")

        response = self.client.get(reverse("event-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_filter_by_status(self):
        """GET /events/?status= returns only matching events."""
        make_event(title="Upcoming Event", status="upcoming")
        make_event(title="Completed Event", venue="Mumbai", status="completed")

        response = self.client.get(reverse("event-list"), {"status": "upcoming"})

        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["title"], "Upcoming Event")

    def test_filter_by_venue(self):
        """GET /events/?venue= performs a case-insensitive partial match."""
        make_event(title="Bangalore Event", venue="Bangalore")
        make_event(title="Mumbai Event", venue="Mumbai")

        response = self.client.get(reverse("event-list"), {"venue": "bangalore"})

        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["title"], "Bangalore Event")


class ReservationViewSetTests(APITestCase):
    """Tests for reservation creation, cancellation, and filtering."""

    def test_create_reservation_deducts_seats(self):
        """POST /reservations/ creates a reservation and deducts event seats."""
        event = make_event(total_seats=10, available_seats=10)

        payload = {
            "event": event.id,
            "attendee_name": "Priya Sharma",
            "attendee_email": "priya@example.com",
            "seats_reserved": 2,
        }
        response = self.client.post(reverse("reservation-list"), payload)

        event.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(event.available_seats, 8)

    def test_reject_overbooking(self):
        """POST /reservations/ rejects requests exceeding available seats."""
        event = make_event(total_seats=10, available_seats=1)

        payload = {
            "event": event.id,
            "attendee_name": "Priya Sharma",
            "attendee_email": "priya@example.com",
            "seats_reserved": 2,
        }
        response = self.client.post(reverse("reservation-list"), payload)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Only 1 seat(s) available.", str(response.data))

    def test_cancel_reservation_restores_seats(self):
        """POST /reservations/{id}/cancel/ cancels the reservation and restores seats."""
        event = make_event(total_seats=10, available_seats=8)
        reservation = Reservation.objects.create(
            event=event,
            attendee_name="Priya Sharma",
            attendee_email="priya@example.com",
            seats_reserved=2,
            status="confirmed",
        )

        response = self.client.post(
            reverse("reservation-cancel", args=[reservation.id])
        )

        event.refresh_from_db()
        reservation.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(event.available_seats, 10)
        self.assertEqual(reservation.status, "cancelled")

    def test_filter_reservations_by_event_id(self):
        """GET /reservations/?event_id= returns only matching reservations."""
        event_one = make_event(title="Event One")
        event_two = make_event(title="Event Two", venue="Mumbai")
        Reservation.objects.create(
            event=event_one,
            attendee_name="Priya Sharma",
            attendee_email="priya@example.com",
            seats_reserved=1,
        )
        Reservation.objects.create(
            event=event_two,
            attendee_name="Rahul Verma",
            attendee_email="rahul@example.com",
            seats_reserved=1,
        )

        response = self.client.get(
            reverse("reservation-list"), {"event_id": event_one.id}
        )

        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["attendee_name"], "Priya Sharma")


class RequestLoggingMiddlewareTests(APITestCase):
    """Tests confirming the middleware logs every request."""

    def test_middleware_logs_request(self):
        """A request logs its method, path, status code, and duration."""
        with self.assertLogs("events.middleware", level="INFO") as captured:
            self.client.get(reverse("event-list"))

        self.assertTrue(
            any("GET" in message and "/events/" in message for message in captured.output)
        )