#!/usr/bin/env python
"""
RPA Web Scraper - ScrapeThisSite
================================
Um RPA completo para extrair dados de todas as páginas do sandbox scrapethissite.com
Suporta execução com e sem interface visual (headless/visual).

Usage:
    python main.py --headless --scraper all
    python main.py --visual --scraper countries
    python main.py --headless --scraper hockey,oscar
"""
import argparse
import sys
import os
from datetime import datetime

# Add scrapers to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from scrapers import (
    CountriesScraper,
    HockeyScraper,
    OscarScraper
)

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.progress import Progress, SpinnerColumn, TextColumn
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False


# Available scrapers
SCRAPERS = {
    "countries": CountriesScraper,
    "hockey": HockeyScraper,
    "oscar": OscarScraper
}


def print_banner():
    """Print a nice startup banner."""
    banner = """
    ╔═══════════════════════════════════════════════════════════════╗
    ║           🤖 RPA Web Scraper - ScrapeThisSite                 ║
    ║              Python + Playwright Automation                   ║
    ╚═══════════════════════════════════════════════════════════════╝
    """
    if RICH_AVAILABLE:
        console = Console()
        console.print(Panel(banner, style="bold blue"))
    else:
        print(banner)


def print_results(results: list):
    """Print scraping results in a formatted table."""
    if RICH_AVAILABLE:
        console = Console()
        table = Table(title="📊 Scraping Results")
        table.add_column("Scraper", style="cyan", no_wrap=True)
        table.add_column("Items", style="magenta")
        table.add_column("Output File", style="green")
        
        for result in results:
            table.add_row(
                result.get("scraper", "N/A"),
                str(result.get("total_items", 0)),
                result.get("output_file", "N/A")
            )
        
        console.print(table)
    else:
        print("\n📊 Scraping Results:")
        print("-" * 60)
        for result in results:
            print(f"  Scraper: {result.get('scraper', 'N/A')}")
            print(f"  Items: {result.get('total_items', 0)}")
            print(f"  Output: {result.get('output_file', 'N/A')}")
            print("-" * 60)


def run_scraper(scraper_name: str, headless: bool, output_dir: str) -> dict:
    """Run a single scraper and return results."""
    if scraper_name not in SCRAPERS:
        return {"error": f"Unknown scraper: {scraper_name}"}
    
    scraper_class = SCRAPERS[scraper_name]
    scraper = scraper_class(headless=headless, output_dir=output_dir)
    
    print(f"\n🔄 Running {scraper_name} scraper...")
    
    try:
        result = scraper.run()
        print(f"✅ {scraper_name}: {result.get('total_items', 0)} items extracted")
        return result
    except Exception as e:
        error_msg = f"❌ Error in {scraper_name}: {str(e)}"
        print(error_msg)
        return {"scraper": scraper_name, "error": str(e), "total_items": 0}


def main():
    """Main entry point for the RPA scraper."""
    parser = argparse.ArgumentParser(
        description="RPA Web Scraper for ScrapeThisSite.com",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --headless --scraper all
  python main.py --visual --scraper countries
  python main.py --headless --scraper hockey,oscar
  python main.py --visual --scraper frames --output ./data
        """
    )
    
    # Execution mode
    mode_group = parser.add_mutually_exclusive_group(required=True)
    mode_group.add_argument(
        "--headless",
        action="store_true",
        help="Run without browser UI (faster, for automation)"
    )
    mode_group.add_argument(
        "--visual",
        action="store_true",
        help="Run with visible browser (for debugging/watching)"
    )
    
    # Scraper selection
    parser.add_argument(
        "--scraper", "-s",
        type=str,
        default="all",
        help=f"Scrapers to run: all, or comma-separated list of: {', '.join(SCRAPERS.keys())}"
    )
    
    # Output directory
    parser.add_argument(
        "--output", "-o",
        type=str,
        default="output",
        help="Output directory for JSON files (default: output)"
    )
    
    # List scrapers
    parser.add_argument(
        "--list",
        action="store_true",
        help="List available scrapers and exit"
    )
    
    args = parser.parse_args()
    
    # List scrapers if requested
    if args.list:
        print("\n📋 Available Scrapers:")
        print("-" * 40)
        for name in SCRAPERS:
            print(f"  • {name}")
        print("\nUse --scraper all to run all scrapers")
        print("Or specify multiple: --scraper countries,hockey")
        return 0
    
    # Print banner
    print_banner()
    
    # Determine headless mode
    headless = args.headless
    mode_text = "🔇 Headless" if headless else "👁️ Visual"
    print(f"\nMode: {mode_text}")
    print(f"Output: {args.output}")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Parse scraper selection
    if args.scraper.lower() == "all":
        selected_scrapers = list(SCRAPERS.keys())
    else:
        selected_scrapers = [s.strip().lower() for s in args.scraper.split(",")]
        
        # Validate scrapers
        invalid = [s for s in selected_scrapers if s not in SCRAPERS]
        if invalid:
            print(f"\n❌ Unknown scrapers: {', '.join(invalid)}")
            print(f"Available: {', '.join(SCRAPERS.keys())}")
            return 1
    
    print(f"\n📦 Scrapers to run: {', '.join(selected_scrapers)}")
    print("=" * 60)
    
    # Run selected scrapers
    results = []
    for scraper_name in selected_scrapers:
        result = run_scraper(scraper_name, headless, args.output)
        results.append(result)
    
    # Print summary
    print("\n" + "=" * 60)
    print_results(results)
    
    # Calculate totals
    total_items = sum(r.get("total_items", 0) for r in results)
    errors = sum(1 for r in results if "error" in r)
    
    print(f"\n📈 Total items extracted: {total_items}")
    if errors:
        print(f"⚠️  Errors: {errors}")
    print(f"🏁 Finished: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    return 0 if errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
