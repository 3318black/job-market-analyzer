import os
import sys
from dotenv import load_dotenv

# Add parent directory to path to ensure modules are importable
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from services.scraper_infojobs import InfoJobsScraper

def main():
    """Trigger the InfoJobs scraper and save raw offers to the database."""
    print("=== Job Market Analyzer Scraper ===")
    
    # Load environment variables
    load_dotenv()
    
    # Initialize Flask app and context
    app = create_app()
    with app.app_context():
        scraper = InfoJobsScraper()
        print("Scraper initialized. Running collection...")
        try:
            count = scraper.run()
            print(f"\nScrape completed successfully! Saved {count} new raw jobs.")
        except Exception as e:
            print(f"\nAn error occurred during scraping: {e}", file=sys.stderr)
            sys.exit(1)

if __name__ == "__main__":
    main()
