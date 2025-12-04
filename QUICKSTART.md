# Quick Start Guide

Get up and running with the AES Events Scraper in 5 minutes.

## Installation

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Install Playwright browser
playwright install chromium
```

## Run the Scraper

```bash
# Basic usage - scrape and export to JSON
python main.py

# See the browser in action (debugging)
python main.py --visible

# Export to CSV
python main.py --format csv

# Export to both JSON and CSV
python main.py --format both
```

## What You'll Get

After running, check the `output/` directory:

```
output/
└── aes_events_20251204_103000.json
```

Example output:

```json
[
  {
    "title": "National Championship Tournament",
    "date_start": "2025-01-15",
    "date_end": "2025-01-17",
    "location": "Los Angeles, CA",
    "venue": "Convention Center",
    "url": "https://www.advancedeventsystems.com/event/12345",
    "scraped_at": "2025-12-04T10:30:00"
  }
]
```

## Troubleshooting

### No events found?

Run with visible browser to see what's happening:

```bash
python main.py --visible
```

Check the debug output:
- `output/debug_page.html` - The actual HTML received
- `logs/scraper.log` - Detailed logs

### Site blocking requests?

The scraper uses browser automation to bypass blocks, but if issues persist:

1. Increase the delay in `config.py`:
   ```python
   PAGE_LOAD_DELAY = 5  # Wait 5 seconds
   ```

2. Update the user agent in `config.py`

## Programmatic Usage

```python
from scraper import AESEventsScraper

# Create scraper
scraper = AESEventsScraper(headless=True)

# Scrape events
events = scraper.scrape()

# Access events
for event in events:
    print(f"{event.title} - {event.date_start}")

# Export results
scraper.export_results(format='json')
```

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [example_usage.py](example_usage.py) for more examples
- Customize `config.py` for your needs

## Need Help?

1. Check logs: `logs/scraper.log`
2. Review the [README.md](README.md) troubleshooting section
3. Open an issue with debug information
