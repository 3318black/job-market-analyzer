from app import db
from models.city import City
from models.skill import Skill
from models.job import Job
from models.raw_job import RawJob

def load_jobs_data(transformed_jobs, processed_raw_ids):
    """Load transformed job data into cities, skills, jobs, and job_skills tables.
    Also mark raw jobs as processed.
    
    Args:
        transformed_jobs: List of transformed job dictionaries.
        processed_raw_ids: List of database IDs of raw jobs that were processed.
        
    Returns:
        Number of successfully loaded jobs.
    """
    if not transformed_jobs:
        return 0

    loaded_count = 0
    
    try:
        # Cache to prevent database queries during loop
        cities_cache = {c.name: c for c in City.query.all()}
        skills_cache = {s.name: s for s in Skill.query.all()}

        for job_data in transformed_jobs:
            city_name = job_data["city"]
            
            # Get or create City
            if city_name not in cities_cache:
                city = City(name=city_name)
                db.session.add(city)
                db.session.flush() # Populate ID
                cities_cache[city_name] = city
            else:
                city = cities_cache[city_name]

            # Create Job
            job = Job(
                title=job_data["title"],
                company=job_data["company"],
                city_id=city.id,
                salary_min=job_data["salary_min"],
                salary_max=job_data["salary_max"],
                contract_type=job_data["contract_type"],
                category=job_data["category"],
                seniority=job_data["seniority"],
                source=job_data["source"],
                source_url=job_data["source_url"],
                published_at=job_data["published_at"]
            )
            
            # Match and associate Skills
            job_skills = []
            for skill_name in job_data["skills"]:
                if skill_name not in skills_cache:
                    skill = Skill(name=skill_name)
                    db.session.add(skill)
                    db.session.flush() # Populate ID
                    skills_cache[skill_name] = skill
                else:
                    skill = skills_cache[skill_name]
                job_skills.append(skill)
                
            job.skills = job_skills
            db.session.add(job)
            loaded_count += 1

        # Mark raw jobs as processed
        if processed_raw_ids:
            RawJob.query.filter(RawJob.id.in_(processed_raw_ids)).update(
                {RawJob.processed: True},
                synchronize_session=False
            )

        db.session.commit()
        return loaded_count

    except Exception as e:
        db.session.rollback()
        print(f"Error during loading phase of ETL: {e}")
        raise e
