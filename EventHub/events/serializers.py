from rest_framework import serializers

from .models import Event, Reservation


class EventSerializer(serializers.ModelSerializer):
    """Serializer for the Event model, including reservation count."""

    reservations_count = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "id",
            "title",
            "venue",
            "date",
            "total_seats",
            "available_seats",
            "status",
            "created_at",
            "reservations_count",
        ]

    def get_reservations_count(self, obj):
        """Return the number of confirmed reservations for this event."""
        return obj.reservations.filter(status="confirmed").count()

    def validate(self, data):
        """Ensure available seats never exceed total seats."""
        total_seats = data.get(
            "total_seats",
            getattr(self.instance, "total_seats", None),
        )
        available_seats = data.get(
            "available_seats",
            getattr(self.instance, "available_seats", None),
        )

        if available_seats is not None and total_seats is not None:
            if available_seats > total_seats:
                raise serializers.ValidationError(
                    "available_seats cannot exceed total_seats."
                )

        return data


class ReservationSerializer(serializers.ModelSerializer):
    """Serializer for the Reservation model, including booking validation."""

    class Meta:
        model = Reservation
        fields = [
            "id",
            "event",
            "attendee_name",
            "attendee_email",
            "seats_reserved",
            "status",
            "created_at",
        ]
        read_only_fields = ["status", "created_at"]

    def validate_seats_reserved(self, value):
        """Ensure at least one seat is being reserved."""
        if value < 1:
            raise serializers.ValidationError("Must reserve at least 1 seat.")
        return value

    def validate(self, data):
        """Ensure the event can accept reservations and has enough seats."""
        event = data.get("event", getattr(self.instance, "event", None))
        seats_reserved = data.get(
            "seats_reserved",
            getattr(self.instance, "seats_reserved", None),
        )

        if event.status not in ("upcoming", "ongoing"):
            raise serializers.ValidationError(
                f"Cannot reserve seats for a {event.status} event."
            )

        if seats_reserved > event.available_seats:
            raise serializers.ValidationError(
                f"Only {event.available_seats} seat(s) available."
            )

        return data

    def create(self, validated_data):
        """Create a reservation and deduct seats from the related event."""
        event = validated_data["event"]
        seats_reserved = validated_data["seats_reserved"]

        event.available_seats -= seats_reserved
        event.save()

        reservation = Reservation.objects.create(**validated_data)
        return reservation