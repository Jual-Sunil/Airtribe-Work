from abc import ABC, abstractmethod
from datetime import datetime


class BaseEntity(ABC):
    """Abstract base for all domain entities."""

    @abstractmethod
    def validate(self):
        """Raise ValueError if the entity's data is invalid."""

    def to_dict(self):
        """Return entity attributes as a plain dictionary."""
        return {key: value for key, value in self.__dict__.items()}


class Reporter(BaseEntity):
    """Represents a person who can report issues."""

    def __init__(self, id, name, email, team):
        self.id = id
        self.name = name
        self.email = email
        self.team = team

    def validate(self):
        """Ensure name and email meet the minimum requirements."""
        if not self.name or not self.name.strip():
            raise ValueError("Name cannot be empty.")
        if "@" not in self.email:
            raise ValueError("Email must contain '@'.")

    def to_dict(self):
        """Return reporter data as a dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "team": self.team,
        }


class Issue(BaseEntity):
    """Represents a single engineering issue."""

    VALID_STATUSES = {"open", "in_progress", "resolved", "closed"}
    VALID_PRIORITIES = {"low", "medium", "high", "critical"}

    def __init__(self, id, title, description, status, priority, reporter_id, created_at=None):
        self.id = id
        self.title = title
        self.description = description
        self.status = status
        self.priority = priority
        self.reporter_id = reporter_id
        self.created_at = created_at or str(datetime.now())

    def validate(self):
        """Check that title, status, and priority are all valid."""
        if not self.title or not self.title.strip():
            raise ValueError("Title cannot be empty.")
        if self.status not in self.VALID_STATUSES:
            raise ValueError(f"Status must be one of: {', '.join(self.VALID_STATUSES)}.")
        if self.priority not in self.VALID_PRIORITIES:
            raise ValueError(f"Priority must be one of: {', '.join(self.VALID_PRIORITIES)}.")

    def describe(self):
        """Return a short human-readable summary of the issue."""
        return f"{self.title} [{self.priority}]"

    def to_dict(self):
        """Return issue data as a dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "reporter_id": self.reporter_id,
            "created_at": self.created_at,
        }


class CriticalIssue(Issue):
    """An issue flagged as critical — needs immediate attention."""

    def describe(self):
        """Return an urgent-prefixed summary."""
        return f"[URGENT] {self.title} — needs immediate attention"


class LowPriorityIssue(Issue):
    """An issue that can be handled whenever time allows."""

    def describe(self):
        """Return a relaxed summary indicating low urgency."""
        return f"{self.title} — low priority, handle when free"
