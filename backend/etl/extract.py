from models.raw_job import RawJob

def extract_unprocessed_jobs():
    """Extract all raw jobs that have not been processed yet.
    
    Returns:
        List of RawJob models.
    """
    return RawJob.query.filter_by(processed=False).all()
