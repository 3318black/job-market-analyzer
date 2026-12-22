from flask import Blueprint, request, jsonify
from sqlalchemy import func

from app import db
from models.skill import Skill, job_skills

skills_bp = Blueprint('skills', __name__, url_prefix='/api/skills')


@skills_bp.route('', methods=['GET'])
def get_skills():
    """Return all skills with their job counts, sorted by popularity.

    Query params:
        page (int): Page number, default 1
        per_page (int): Items per page, default 50, max 200
        search (str): Partial match filter on skill name
    """
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 50, type=int), 200)
    search = request.args.get('search')

    query = db.session.query(
        Skill.id,
        Skill.name,
        func.count(job_skills.c.job_id).label('job_count')
    ).outerjoin(job_skills, Skill.id == job_skills.c.skill_id)\
     .group_by(Skill.id, Skill.name)

    if search:
        query = query.filter(Skill.name.ilike(f'%{search}%'))

    query = query.order_by(func.count(job_skills.c.job_id).desc())

    # Manual pagination on aggregated query
    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()

    return jsonify({
        "data": [
            {"id": s.id, "name": s.name, "job_count": s.job_count}
            for s in items
        ],
        "meta": {
            "page": page,
            "per_page": per_page,
            "total": total
        }
    }), 200
