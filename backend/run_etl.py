import os
import sys
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from etl.pipeline import run_etl

def main():
    """Trigger the ETL process within Flask application context."""
    print("=== Job Market Analyzer ETL CLI ===")
    
    # Load environment variables
    load_dotenv()
    
    # Initialize Flask app and context
    app = create_app()
    with app.app_context():
        try:
            extracted, loaded = run_etl()
            print(f"\nETL completed successfully! Processed {extracted} raw records and loaded {loaded} clean jobs.")
        except Exception as e:
            print(f"\nAn error occurred during ETL: {e}", file=sys.stderr)
            sys.exit(1)

if __name__ == "__main__":
    main()
