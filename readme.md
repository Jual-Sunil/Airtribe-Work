# EventHub

EventHub is a simple backend API for an event ticketing platform. It lets you create events, reserve seats, and cancel reservations.

## What it does

- Create, view, update, and delete events
- Filter events by status or venue
- Reserve seats for an event
- Automatically deduct seats when a reservation is made
- Prevent overbooking
- Cancel a reservation and restore its seats
- Filter reservations by event
- Log every request (method, path, status code, and duration) to the terminal

## Requirements

- Python 3.10 or newer
- pip

## Setup

### 1. Create a virtual environment

```bash
python -m venv env
```

### 2. Activate the virtual environment

On Windows:

```bash
env\Scripts\activate
```

On macOS/Linux:

```bash
source env/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Run the tests

```bash
python manage.py test events
```

### 6. Start the server

```bash
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`.

## Endpoints

### Events

| Method | URL | Description |
|---|---|---|
| GET | `/events/` | List all events |
| POST | `/events/` | Create a new event |
| GET | `/events/{id}/` | Get details of one event |
| PUT | `/events/{id}/` | Update an event (all fields) |
| PATCH | `/events/{id}/` | Update an event (some fields) |
| DELETE | `/events/{id}/` | Delete an event |
| GET | `/events/?status=upcoming` | Filter events by status |
| GET | `/events/?venue=bangalore` | Filter events by venue (partial match) |

**Sample event payload:**

```json
{
    "title": "PyCon India 2025",
    "venue": "NIMHANS Convention Centre, Bangalore",
    "date": "2025-09-20",
    "total_seats": 500,
    "available_seats": 500,
    "status": "upcoming"
}
```

### Reservations

| Method | URL | Description |
|---|---|---|
| GET | `/reservations/` | List all reservations |
| POST | `/reservations/` | Create a reservation |
| GET | `/reservations/{id}/` | Get details of one reservation |
| PUT | `/reservations/{id}/` | Update a reservation (all fields) |
| PATCH | `/reservations/{id}/` | Update a reservation (some fields) |
| DELETE | `/reservations/{id}/` | Delete a reservation |
| POST | `/reservations/{id}/cancel/` | Cancel a reservation and restore its seats |
| GET | `/reservations/?event_id=1` | Filter reservations by event |

**Sample reservation payload:**

```json
{
    "event": 1,
    "attendee_name": "Priya Sharma",
    "attendee_email": "priya@example.com",
    "seats_reserved": 2
}
```

**What happens when you create a reservation:**

- If there are enough seats, the reservation is created and the event's `available_seats` goes down. Returns `201 Created`.
- If there aren't enough seats, you get `400 Bad Request`:

```json
{
    "non_field_errors": ["Only 1 seat(s) available."]
}
```

**What happens when you cancel a reservation:**

- The reservation's status changes to `cancelled`.
- The seats are added back to the event's `available_seats`.
- If the reservation is already cancelled, you get `400 Bad Request`:

```json
{
    "error": "Already cancelled."
}
```

## Design decision

When a reservation is created, the seat count on the related event is updated in the same `create()` method inside `ReservationSerializer`. Both writes (creating the reservation and updating the event) happen together in one place, which keeps the logic simple and easy to follow.