"""Configuration settings for the AES Events Scraper."""

import os
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "output"
LOGS_DIR = BASE_DIR / "logs"

# Create directories if they don't exist
OUTPUT_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Target URLs
BASE_URL = "https://www.advancedeventsystems.com"
EVENTS_URL = f"{BASE_URL}/events"
RESULTS_URL = "https://results.advancedeventsystems.com"

# Scraper settings
HEADLESS = True  # Set to False to see the browser in action
TIMEOUT = 30000  # 30 seconds
PAGE_LOAD_DELAY = 2  # seconds to wait after page load
RETRY_ATTEMPTS = 3
RETRY_DELAY = 5  # seconds between retries

# Browser settings
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# Data export settings
EXPORT_FORMAT = "json"  # Options: json, csv, both
EXPORT_FILENAME_PREFIX = "aes_events"

# Logging
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR
LOG_FILE = LOGS_DIR / "scraper.log"
