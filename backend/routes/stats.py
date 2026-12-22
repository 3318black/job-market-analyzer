from flask import Blueprint, request, jsonify
from sqlalchemy import func

from app import db
from models.job import Job
from models.city import City
from models.skill import Skill, job_skills

stats_bp = Blueprint('stats', __name__, url_prefix='/api/stats')


@stats_bp.route('', methods=['GET'])
def get_stats():
    """Return global statistics about the job market.

    Returns:
        total_jobs: total count of clean jobs
        total_cities: number of unique cities
        total_skills: number of unique skills
        avg_salary_min: average minimum salary
        avg_salary_max: average maximum salary
        jobs_by_category: count per category
        jobs_by_seniority: count per seniority level
        top_cities: top 10 cities by job count
        top_skills: top 15 skills by job count
    """
    total_jobs = Job.query.count()
    total_cities = City.query.count()
    total_skills = Skill.query.count()

    # Average salaries (exclude NULLs)
    avg_salary = db.session.query(
        func.avg(Job.salary_min),
        func.avg(Job.salary_max)
    ).filter(Job.salary_min.isnot(None)).first()

    avg_salary_min = round(float(avg_salary[0]), 2) if avg_salary[0] else None
    avg_salary_max = round(float(avg_salary[1]), 2) if avg_salary[1] else None

    # Jobs by category
    cats = db.session.query(
        Job.category, func.count(Job.id)
    ).group_by(Job.category).all()
    jobs_by_category = {cat: count for cat, count in cats}

    # Jobs by seniority
    seniorities = db.session.query(
        Job.seniority, func.count(Job.id)
    ).group_by(Job.seniority).all()
    jobs_by_seniority = {s: count for s, count in seniorities}

    # Top 10 cities
    top_cities = db.session.query(
        City.name, func.count(Job.id)
    ).join(Job, City.id == Job.city_id)\
     .group_by(City.name)\
     .order_by(func.count(Job.id).desc())\
     .limit(10).all()
    top_cities_list = [{"city": name, "count": count} for name, count in top_cities]

    # Top 15 skills
    top_skills = db.session.query(
        Skill.name, func.count(job_skills.c.job_id)
    ).join(job_skills, Skill.id == job_skills.c.skill_id)\
     .group_by(Skill.name)\
     .order_by(func.count(job_skills.c.job_id).desc())\
     .limit(15).all()
    top_skills_list = [{"skill": name, "count": count} for name, count in top_skills]

    return jsonify({
        "data": {
            "total_jobs": total_jobs,
            "total_cities": total_cities,
            "total_skills": total_skills,
            "avg_salary_min": avg_salary_min,
            "avg_salary_max": avg_salary_max,
            "jobs_by_category": jobs_by_category,
            "jobs_by_seniority": jobs_by_seniority,
            "top_cities": top_cities_list,
            "top_skills": top_skills_list
        }
    }), 200
