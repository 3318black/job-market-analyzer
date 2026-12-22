from flask import Blueprint, request, jsonify
from sqlalchemy import func

from app import db
from models.job import Job
from models.city import City
from models.skill import Skill, job_skills

jobs_bp = Blueprint('jobs', __name__, url_prefix='/api/jobs')


@jobs_bp.route('', methods=['GET'])
def get_jobs():
    """Return a paginated, filterable list of jobs.

    Query params:
        page (int): Page number, default 1
        per_page (int): Items per page, default 20, max 100
        city (str): Filter by city name
        skill (str): Filter by skill name
        category (str): Filter by category
        seniority (str): Filter by seniority
        salary_min (float): Minimum salary filter
        salary_max (float): Maximum salary filter
    """
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 20, type=int), 100)

    query = Job.query

    # --- Filters ---
    city = request.args.get('city')
    if city:
        query = query.join(City).filter(City.name.ilike(f'%{city}%'))

    skill = request.args.get('skill')
    if skill:
        query = query.filter(
            Job.skills.any(Skill.name.ilike(f'%{skill}%'))
        )

    category = request.args.get('category')
    if category:
        query = query.filter(Job.category == category)

    seniority = request.args.get('seniority')
    if seniority:
        query = query.filter(Job.seniority == seniority)

    salary_min = request.args.get('salary_min', type=float)
    if salary_min is not None:
        query = query.filter(Job.salary_min >= salary_min)

    salary_max = request.args.get('salary_max', type=float)
    if salary_max is not None:
        query = query.filter(Job.salary_max <= salary_max)

    # --- Pagination ---
    pagination = query.order_by(Job.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return jsonify({
        "data": [job.to_dict() for job in pagination.items],
        "meta": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total
        }
    }), 200


@jobs_bp.route('/<int:job_id>', methods=['GET'])
def get_job(job_id):
    """Return detail of a single job by ID, including skills."""
    job = db.session.get(Job, job_id)
    if not job:
        return jsonify({
            "error": {
                "code": "NOT_FOUND",
                "message": "Job not found"
            }
        }), 404

    return jsonify({
        "data": job.to_dict()
    }), 200
