"""Data models for AES Events."""

from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional, List, Dict, Any
import json


@dataclass
class Event:
    """Represents a volleyball event/tournament."""

    title: str
    event_id: Optional[str] = None
    date_start: Optional[str] = None
    date_end: Optional[str] = None
    location: Optional[str] = None
    venue: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    age_divisions: Optional[List[str]] = None
    event_type: Optional[str] = None
    registration_status: Optional[str] = None
    url: Optional[str] = None
    description: Optional[str] = None
    contact_info: Optional[str] = None
    scraped_at: Optional[str] = None

    def __post_init__(self):
        """Set scraped timestamp."""
        if self.scraped_at is None:
            self.scraped_at = datetime.now().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        """Convert event to dictionary."""
        return asdict(self)

    def to_json(self) -> str:
        """Convert event to JSON string."""
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Event':
        """Create Event from dictionary."""
        return cls(**data)


class EventCollection:
    """Collection of events with export functionality."""

    def __init__(self):
        self.events: List[Event] = []

    def add(self, event: Event):
        """Add an event to the collection."""
        self.events.append(event)

    def extend(self, events: List[Event]):
        """Add multiple events to the collection."""
        self.events.extend(events)

    def to_list(self) -> List[Dict[str, Any]]:
        """Convert all events to list of dictionaries."""
        return [event.to_dict() for event in self.events]

    def to_json(self, filepath: str):
        """Export events to JSON file."""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.to_list(), f, indent=2, ensure_ascii=False)

    def to_csv(self, filepath: str):
        """Export events to CSV file."""
        import csv

        if not self.events:
            return

        # Get all unique keys from all events
        keys = set()
        for event in self.events:
            keys.update(event.to_dict().keys())

        keys = sorted(keys)

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            for event in self.events:
                row = event.to_dict()
                # Convert lists to strings
                for key, value in row.items():
                    if isinstance(value, list):
                        row[key] = ', '.join(str(v) for v in value)
                writer.writerow(row)

    def __len__(self) -> int:
        """Return number of events."""
        return len(self.events)

    def __iter__(self):
        """Iterate over events."""
        return iter(self.events)

    def __getitem__(self, index: int) -> Event:
        """Get event by index."""
        return self.events[index]
