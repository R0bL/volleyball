"""Core scraper implementation for AES Events."""

import logging
import time
from typing import List, Optional, Dict, Any
from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext
from bs4 import BeautifulSoup

from models import Event, EventCollection
import config


class AESEventsScraper:
    """Scraper for Advanced Event Systems events."""

    def __init__(self, headless: bool = True):
        """Initialize the scraper.

        Args:
            headless: Whether to run browser in headless mode
        """
        self.headless = headless
        self.logger = self._setup_logger()
        self.events = EventCollection()

    def _setup_logger(self) -> logging.Logger:
        """Set up logging configuration."""
        logger = logging.getLogger('AESEventsScraper')
        logger.setLevel(getattr(logging, config.LOG_LEVEL))

        # File handler
        fh = logging.FileHandler(config.LOG_FILE)
        fh.setLevel(logging.DEBUG)

        # Console handler
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)

        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        fh.setFormatter(formatter)
        ch.setFormatter(formatter)

        logger.addHandler(fh)
        logger.addHandler(ch)

        return logger

    def scrape(self, url: str = config.EVENTS_URL) -> EventCollection:
        """Main scraping method.

        Args:
            url: URL to scrape

        Returns:
            EventCollection with scraped events
        """
        self.logger.info(f"Starting scrape of {url}")

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=self.headless)
            context = browser.new_context(
                user_agent=config.USER_AGENT,
                viewport={'width': 1920, 'height': 1080}
            )
            page = context.new_page()

            try:
                # Navigate to page with retries
                html_content = self._load_page_with_retry(page, url)

                if html_content:
                    # Parse the HTML
                    events = self._parse_events(html_content, url)
                    self.events.extend(events)
                    self.logger.info(f"Successfully scraped {len(events)} events")
                else:
                    self.logger.error("Failed to load page content")

            except Exception as e:
                self.logger.error(f"Error during scraping: {str(e)}", exc_info=True)
            finally:
                context.close()
                browser.close()

        return self.events

    def _load_page_with_retry(
        self,
        page: Page,
        url: str,
        max_attempts: int = config.RETRY_ATTEMPTS
    ) -> Optional[str]:
        """Load page with retry logic.

        Args:
            page: Playwright page object
            url: URL to load
            max_attempts: Maximum number of retry attempts

        Returns:
            HTML content if successful, None otherwise
        """
        for attempt in range(max_attempts):
            try:
                self.logger.info(f"Attempt {attempt + 1}/{max_attempts} to load {url}")

                # Navigate to page
                response = page.goto(url, timeout=config.TIMEOUT, wait_until='networkidle')

                if response and response.status == 200:
                    # Wait for dynamic content to load
                    time.sleep(config.PAGE_LOAD_DELAY)

                    # Try to wait for common content indicators
                    try:
                        page.wait_for_selector('body', timeout=5000)
                    except:
                        pass

                    html_content = page.content()
                    self.logger.info(f"Successfully loaded page (status: {response.status})")
                    return html_content
                else:
                    status = response.status if response else "No response"
                    self.logger.warning(f"Received status: {status}")

            except Exception as e:
                self.logger.warning(f"Attempt {attempt + 1} failed: {str(e)}")

                if attempt < max_attempts - 1:
                    sleep_time = config.RETRY_DELAY * (attempt + 1)
                    self.logger.info(f"Waiting {sleep_time} seconds before retry...")
                    time.sleep(sleep_time)

        self.logger.error(f"Failed to load page after {max_attempts} attempts")
        return None

    def _parse_events(self, html: str, base_url: str) -> List[Event]:
        """Parse events from HTML content.

        Args:
            html: HTML content
            base_url: Base URL for relative links

        Returns:
            List of Event objects
        """
        soup = BeautifulSoup(html, 'lxml')
        events = []

        self.logger.info("Parsing events from HTML...")

        # Common patterns for event listings
        # These selectors will need to be adjusted based on actual site structure
        event_containers = self._find_event_containers(soup)

        if not event_containers:
            self.logger.warning("No event containers found. HTML structure may have changed.")
            # Save HTML for debugging
            debug_file = config.OUTPUT_DIR / "debug_page.html"
            with open(debug_file, 'w', encoding='utf-8') as f:
                f.write(html)
            self.logger.info(f"Saved HTML to {debug_file} for debugging")

        for container in event_containers:
            try:
                event = self._extract_event_data(container, base_url)
                if event:
                    events.append(event)
            except Exception as e:
                self.logger.error(f"Error extracting event: {str(e)}", exc_info=True)

        return events

    def _find_event_containers(self, soup: BeautifulSoup) -> List:
        """Find event container elements.

        Args:
            soup: BeautifulSoup object

        Returns:
            List of event container elements
        """
        # Try multiple selectors (these are common patterns)
        selectors = [
            '.event-item',
            '.event-card',
            '[class*="event"]',
            'article',
            '.tournament',
            '[data-event-id]',
            'div[class*="card"]',
            'div[class*="list-item"]'
        ]

        for selector in selectors:
            containers = soup.select(selector)
            if containers and len(containers) > 0:
                self.logger.info(f"Found {len(containers)} containers with selector: {selector}")
                return containers

        # Fallback: look for any structured content
        containers = soup.find_all(['article', 'div'], class_=True)
        if containers:
            self.logger.info(f"Found {len(containers)} potential containers using fallback")

        return containers

    def _extract_event_data(self, container, base_url: str) -> Optional[Event]:
        """Extract event data from container element.

        Args:
            container: BeautifulSoup element containing event data
            base_url: Base URL for relative links

        Returns:
            Event object if data extracted successfully
        """
        # Extract title
        title = None
        for selector in ['h1', 'h2', 'h3', 'h4', '.title', '.event-title', '.name']:
            element = container.find(selector)
            if element:
                title = element.get_text(strip=True)
                break

        if not title:
            return None

        # Extract URL
        url = None
        link = container.find('a', href=True)
        if link:
            url = link['href']
            if url and not url.startswith('http'):
                url = f"{base_url}{url}" if url.startswith('/') else f"{base_url}/{url}"

        # Extract dates
        date_text = None
        for selector in ['.date', '.event-date', '[class*="date"]', 'time']:
            element = container.find(selector)
            if element:
                date_text = element.get_text(strip=True)
                break

        # Extract location
        location = None
        for selector in ['.location', '.venue', '[class*="location"]', '.address']:
            element = container.find(selector)
            if element:
                location = element.get_text(strip=True)
                break

        # Extract description
        description = None
        for selector in ['.description', '.details', 'p']:
            element = container.find(selector)
            if element:
                description = element.get_text(strip=True)
                if len(description) > 500:  # Reasonable description length
                    break

        # Create event object
        event = Event(
            title=title,
            url=url,
            date_start=date_text,
            location=location,
            description=description
        )

        return event

    def export_results(self, format: str = 'both', prefix: str = None):
        """Export scraped results.

        Args:
            format: Export format ('json', 'csv', or 'both')
            prefix: Filename prefix
        """
        if not self.events or len(self.events) == 0:
            self.logger.warning("No events to export")
            return

        prefix = prefix or config.EXPORT_FILENAME_PREFIX
        timestamp = time.strftime("%Y%m%d_%H%M%S")

        if format in ['json', 'both']:
            json_file = config.OUTPUT_DIR / f"{prefix}_{timestamp}.json"
            self.events.to_json(json_file)
            self.logger.info(f"Exported {len(self.events)} events to {json_file}")

        if format in ['csv', 'both']:
            csv_file = config.OUTPUT_DIR / f"{prefix}_{timestamp}.csv"
            self.events.to_csv(csv_file)
            self.logger.info(f"Exported {len(self.events)} events to {csv_file}")
