import os
import sys

# Ensure backend directory is in path when running as script
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import db
from etl.extract import extract_unprocessed_jobs
from etl.transform import transform_jobs
from etl.load import load_jobs_data

def run_etl():
    """Run the complete ETL pipeline process."""
    print("=== Starting ETL Pipeline ===")
    
    # 1. Extraction
    print("Extracting unprocessed raw jobs...")
    raw_jobs = extract_unprocessed_jobs()
    print(f"Extracted {len(raw_jobs)} unprocessed raw jobs.")
    
    if not raw_jobs:
        print("No new jobs to process. ETL completed.")
        return 0, 0
        
    # 2. Transformation
    print("Transforming and cleaning job data...")
    transformed_jobs, processed_raw_ids = transform_jobs(raw_jobs)
    print(f"Transformation complete. {len(transformed_jobs)} jobs remaining after deduplication/cleaning.")
    
    # 3. Loading
    print("Loading clean data into database...")
    loaded_count = load_jobs_data(transformed_jobs, processed_raw_ids)
    print(f"Successfully loaded {loaded_count} jobs and updated raw jobs status.")
    
    print("=== ETL Pipeline Complete ===")
    return len(raw_jobs), loaded_count

if __name__ == "__main__":
    # If run directly as a script
    from dotenv import load_dotenv
    load_dotenv()
    
    from app import create_app
    app = create_app()
    with app.app_context():
        run_etl()
