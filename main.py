#!/usr/bin/env python3
"""Main script to run the AES Events scraper."""

import argparse
import sys
from pathlib import Path

from scraper import AESEventsScraper
import config


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Scrape volleyball events from Advanced Event Systems'
    )
    parser.add_argument(
        '--url',
        default=config.EVENTS_URL,
        help=f'URL to scrape (default: {config.EVENTS_URL})'
    )
    parser.add_argument(
        '--headless',
        action='store_true',
        default=config.HEADLESS,
        help='Run browser in headless mode'
    )
    parser.add_argument(
        '--visible',
        action='store_true',
        help='Run browser in visible mode (opposite of headless)'
    )
    parser.add_argument(
        '--format',
        choices=['json', 'csv', 'both'],
        default=config.EXPORT_FORMAT,
        help='Export format (default: json)'
    )
    parser.add_argument(
        '--output-prefix',
        default=config.EXPORT_FILENAME_PREFIX,
        help=f'Output filename prefix (default: {config.EXPORT_FILENAME_PREFIX})'
    )
    parser.add_argument(
        '--no-export',
        action='store_true',
        help='Scrape but do not export results'
    )

    args = parser.parse_args()

    # Determine headless mode
    headless = args.headless and not args.visible

    print("=" * 70)
    print("AES Events Scraper")
    print("=" * 70)
    print(f"Target URL: {args.url}")
    print(f"Headless mode: {headless}")
    print(f"Export format: {args.format}")
    print("=" * 70)
    print()

    # Create and run scraper
    scraper = AESEventsScraper(headless=headless)

    try:
        events = scraper.scrape(url=args.url)

        print()
        print("=" * 70)
        print(f"Scraping completed! Found {len(events)} events")
        print("=" * 70)

        # Display first few events
        if len(events) > 0:
            print("\nFirst few events:")
            for i, event in enumerate(events[:5]):
                print(f"\n{i+1}. {event.title}")
                if event.date_start:
                    print(f"   Date: {event.date_start}")
                if event.location:
                    print(f"   Location: {event.location}")
                if event.url:
                    print(f"   URL: {event.url}")

            if len(events) > 5:
                print(f"\n... and {len(events) - 5} more events")

        # Export results
        if not args.no_export and len(events) > 0:
            print("\nExporting results...")
            scraper.export_results(format=args.format, prefix=args.output_prefix)
            print(f"Results saved to {config.OUTPUT_DIR}")
        elif len(events) == 0:
            print("\n⚠ No events found. Check logs for details.")
            print(f"Log file: {config.LOG_FILE}")
            print("\nTroubleshooting tips:")
            print("1. Try running with --visible to see what the browser sees")
            print("2. Check debug_page.html in the output directory")
            print("3. The site structure may have changed - selectors may need updating")

        print()
        return 0 if len(events) > 0 else 1

    except KeyboardInterrupt:
        print("\n\nScraping interrupted by user")
        return 130
    except Exception as e:
        print(f"\n\nError: {str(e)}")
        print(f"Check log file for details: {config.LOG_FILE}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
