#!/usr/bin/env python3
"""Example usage of the AES Events Scraper."""

from scraper import AESEventsScraper
from models import Event, EventCollection
import config


def example_basic_scraping():
    """Example: Basic scraping with default settings."""
    print("Example 1: Basic Scraping")
    print("=" * 50)

    scraper = AESEventsScraper(headless=True)
    events = scraper.scrape()

    print(f"Scraped {len(events)} events")

    if len(events) > 0:
        print("\nFirst event:")
        print(events[0].to_json())

    scraper.export_results(format='both')
    print("\n")


def example_visible_browser():
    """Example: Run with visible browser for debugging."""
    print("Example 2: Visible Browser Mode")
    print("=" * 50)

    scraper = AESEventsScraper(headless=False)
    events = scraper.scrape(url=config.EVENTS_URL)

    print(f"Scraped {len(events)} events")
    print("\n")


def example_custom_parsing():
    """Example: Working with Event objects."""
    print("Example 3: Custom Event Handling")
    print("=" * 50)

    # Create sample events
    collection = EventCollection()

    event1 = Event(
        title="Sample Volleyball Tournament",
        date_start="2025-01-15",
        date_end="2025-01-17",
        location="Los Angeles, CA",
        venue="Convention Center",
        event_type="Tournament",
        age_divisions=["18U", "16U", "14U"]
    )

    event2 = Event(
        title="Regional Championship",
        date_start="2025-02-20",
        location="San Diego, CA",
        url="https://example.com/event/123"
    )

    collection.add(event1)
    collection.add(event2)

    print(f"Created {len(collection)} sample events")

    # Export sample data
    collection.to_json(config.OUTPUT_DIR / "sample_events.json")
    collection.to_csv(config.OUTPUT_DIR / "sample_events.csv")

    print("Exported sample events to output/")
    print("\n")


def example_iterate_events():
    """Example: Iterate through scraped events."""
    print("Example 4: Iterate Through Events")
    print("=" * 50)

    scraper = AESEventsScraper(headless=True)
    events = scraper.scrape()

    # Filter events by criteria
    upcoming_events = []
    for event in events:
        if event.registration_status == "Open":
            upcoming_events.append(event)

    print(f"Found {len(upcoming_events)} events with open registration")

    # Access specific event
    if len(events) > 0:
        first_event = events[0]
        print(f"\nFirst event title: {first_event.title}")

    print("\n")


def main():
    """Run all examples."""
    print("\n" + "=" * 50)
    print("AES Events Scraper - Usage Examples")
    print("=" * 50 + "\n")

    # Uncomment the examples you want to run

    # example_basic_scraping()
    # example_visible_browser()
    example_custom_parsing()
    # example_iterate_events()

    print("Examples completed!")
    print(f"Check {config.OUTPUT_DIR} for exported files")
    print(f"Check {config.LOG_FILE} for logs")


if __name__ == '__main__':
    main()
