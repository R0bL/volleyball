# AES Events Scraper

A robust web scraper for extracting volleyball event data from Advanced Event Systems (advancedeventsystems.com).

## Features

- **Browser Automation**: Uses Playwright to bypass anti-scraping protections
- **Retry Logic**: Automatic retries with exponential backoff
- **Multiple Export Formats**: JSON and CSV output
- **Comprehensive Logging**: Detailed logs for debugging
- **Flexible Configuration**: Easy customization via config.py
- **Error Handling**: Graceful handling of failures with detailed error messages

## Architecture

```
┌─────────────────────────────────────────┐
│         Browser Automation              │
│          (Playwright)                   │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│      Page Navigation & Loading          │
│   (Retry logic, wait strategies)        │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│      HTML Parsing (BeautifulSoup)       │
│   (Multiple selector strategies)        │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│      Data Extraction & Validation       │
│        (Event model objects)            │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│      Storage & Export                   │
│     (JSON, CSV, Database)               │
└─────────────────────────────────────────┘
```

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. **Install Python dependencies:**

```bash
pip install -r requirements.txt
```

2. **Install Playwright browsers:**

```bash
playwright install chromium
```

## Usage

### Basic Usage

Scrape events and export to JSON:

```bash
python main.py
```

### Advanced Options

```bash
# Scrape with visible browser (for debugging)
python main.py --visible

# Export to CSV format
python main.py --format csv

# Export to both JSON and CSV
python main.py --format both

# Scrape a different URL
python main.py --url https://results.advancedeventsystems.com

# Custom output filename prefix
python main.py --output-prefix my_events

# Scrape without exporting (dry run)
python main.py --no-export
```

### Command Line Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `--url` | URL to scrape | https://www.advancedeventsystems.com/events |
| `--headless` | Run browser in headless mode | True |
| `--visible` | Run browser in visible mode | False |
| `--format` | Export format (json, csv, both) | json |
| `--output-prefix` | Output filename prefix | aes_events |
| `--no-export` | Scrape but don't export results | False |

## Configuration

Edit `config.py` to customize scraper behavior:

```python
# Browser settings
HEADLESS = True  # Run browser in background
TIMEOUT = 30000  # Page load timeout (ms)
PAGE_LOAD_DELAY = 2  # Wait time after page load (seconds)

# Retry settings
RETRY_ATTEMPTS = 3  # Number of retry attempts
RETRY_DELAY = 5  # Seconds between retries

# Export settings
EXPORT_FORMAT = "json"  # Default export format
OUTPUT_DIR = "output"  # Output directory
```

## Data Structure

Each scraped event contains the following fields:

```json
{
  "title": "Event Name",
  "event_id": "12345",
  "date_start": "2025-01-15",
  "date_end": "2025-01-17",
  "location": "City, State",
  "venue": "Convention Center",
  "city": "City Name",
  "state": "ST",
  "age_divisions": ["18U", "16U", "14U"],
  "event_type": "Tournament",
  "registration_status": "Open",
  "url": "https://www.advancedeventsystems.com/event/12345",
  "description": "Event description...",
  "contact_info": "contact@example.com",
  "scraped_at": "2025-12-04T10:30:00"
}
```

## Project Structure

```
volleyball/
├── config.py           # Configuration settings
├── models.py           # Data models (Event, EventCollection)
├── scraper.py          # Core scraper implementation
├── main.py             # Main script/entry point
├── requirements.txt    # Python dependencies
├── README.md          # This file
├── .gitignore         # Git ignore rules
├── output/            # Scraped data output (created automatically)
├── logs/              # Log files (created automatically)
└── .git/              # Git repository
```

## Workflow

### 1. Initialization
- Load configuration
- Set up logging
- Initialize browser automation

### 2. Page Loading
- Launch Chromium browser with custom user agent
- Navigate to target URL
- Implement retry logic for failed requests
- Wait for page content to fully load

### 3. Data Extraction
- Parse HTML with BeautifulSoup
- Use multiple selector strategies to find event containers
- Extract structured data from each event
- Validate and transform data into Event objects

### 4. Storage
- Collect all Event objects in EventCollection
- Export to JSON and/or CSV format
- Save to output directory with timestamp

### 5. Error Handling
- Log all operations and errors
- Save HTML for debugging if parsing fails
- Provide actionable troubleshooting tips

## API Research Findings

**No Public API Available**: Based on research, Advanced Event Systems does not provide a publicly documented API for accessing event data. The platform is focused on volleyball tournament management and was acquired by SportsEngine in 2015.

### Attempted Endpoints

- `https://www.advancedeventsystems.com/events` - Returns 403 (blocked)
- `https://results.advancedeventsystems.com/` - Returns 403 (blocked)

### Anti-Scraping Measures

The site implements the following protections:
- 403 Forbidden responses for automated requests
- User agent checking
- Possible rate limiting
- JavaScript-rendered content

This is why the scraper uses browser automation (Playwright) instead of simple HTTP requests.

## Troubleshooting

### No Events Found

1. **Run with visible browser:**
   ```bash
   python main.py --visible
   ```
   This lets you see what the browser actually loads.

2. **Check debug output:**
   - Look at `output/debug_page.html` to see the actual HTML
   - Review `logs/scraper.log` for detailed error messages

3. **Update selectors:**
   If the site structure changed, update selectors in `scraper.py`:
   - `_find_event_containers()` - Find event elements
   - `_extract_event_data()` - Extract data from elements

### 403 Errors Persist

- The site may have updated their anti-scraping measures
- Try adjusting `USER_AGENT` in `config.py`
- Increase `PAGE_LOAD_DELAY` to wait longer for content
- Consider using residential proxies (requires additional setup)

### Slow Performance

- Reduce `PAGE_LOAD_DELAY` in `config.py`
- Use headless mode: `python main.py --headless`
- Run on a faster internet connection

## Legal & Ethical Considerations

- Respect robots.txt and terms of service
- Implement reasonable rate limiting
- Don't overwhelm the target server
- Use scraped data responsibly
- Consider reaching out to AES for official API access

## Future Enhancements

- [ ] Database storage (SQLite/PostgreSQL)
- [ ] Incremental scraping (only new events)
- [ ] Multiple page scraping (pagination handling)
- [ ] Proxy rotation support
- [ ] Scheduled scraping with cron/scheduler
- [ ] REST API wrapper for scraped data
- [ ] React/Vue dashboard for visualization
- [ ] Email notifications for new events

## Dependencies

- **playwright**: Browser automation
- **beautifulsoup4**: HTML parsing
- **requests**: HTTP library (backup)
- **python-dateutil**: Date parsing
- **pandas**: Data manipulation (optional)
- **lxml**: Fast HTML parser

## Contributing

When contributing:
1. Test thoroughly with `--visible` mode
2. Update selectors if site structure changes
3. Add tests for new features
4. Update documentation

## License

This project is for educational and research purposes. Ensure compliance with the target website's terms of service before use.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review logs in `logs/scraper.log`
3. Open an issue with debug information
