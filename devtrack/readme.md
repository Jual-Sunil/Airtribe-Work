# DevTrack

A simple, lightweight Django API for tracking engineering issues.

## Project Overview

- DevTrack lets teams create and query engineering issues and the reporters who file them.
- Intentionally minimal: no database, no authentication, no third-party packages beyond Django itself.

## Setup Instructions

```bash
git clone <repo>
cd devtrack

python -m venv venv
```

**Linux / Mac**
```bash
source venv/bin/activate
```

**Windows**
```powershell
venv\Scripts\activate
```

```bash
pip install django
python manage.py runserver
```

## Endpoints

### Reporters

| Method | URL | Description |
|--------|-----|-------------|
| POST | `/api/reporters/` | Create a reporter |
| GET | `/api/reporters/` | List all reporters |
| GET | `/api/reporters/?id=1` | Get reporter by ID |

### Issues

| Method | URL | Description |
|--------|-----|-------------|
| POST | `/api/issues/` | Create an issue |
| GET | `/api/issues/` | List all issues |
| GET | `/api/issues/?id=1` | Get issue by ID |
| GET | `/api/issues/?status=open` | Filter issues by status |

## Example Request Bodies

**Create a reporter**
```json
{
  "name": "Alice",
  "email": "alice@example.com",
  "team": "Backend"
}
```

**Create an issue**
```json
{
  "title": "Login button not working",
  "description": "Users cannot log in on mobile",
  "status": "open",
  "priority": "critical",
  "reporter_id": 1
}
```

## Design Decision

JSON files (`issues.json`, `reporters.json`) are used instead of a database since the assignment focuses on OOP design, Django routing, and request handling rather than database integration. The Json-file approach keeps the setup dependency-free and the persistence logic easy to follow, plus postgresql integration is not really required right now

## Thunder Client Screenshots (Used in place of Postman)

1. POST - Create reporter

![alt text](image.png)

2. POST - Create critical issue

![alt text](image-1.png)

3. GET - issues filtered by status

![alt text](image-2.png)

4. POST - Trigger a 400

![alt text](image-3.png)

5. POST - Trigger a 404

![alt text](image-4.png)