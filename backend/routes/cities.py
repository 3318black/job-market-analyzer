from flask import Blueprint, request, jsonify
from sqlalchemy import func

from app import db
from models.city import City
from models.job import Job

cities_bp = Blueprint('cities', __name__, url_prefix='/api/cities')


@cities_bp.route('', methods=['GET'])
def get_cities():
    """Return all cities with their job counts, sorted by popularity.

    Query params:
        search (str): Partial match filter on city name
    """
    search = request.args.get('search')

    query = db.session.query(
        City.id,
        City.name,
        func.count(Job.id).label('job_count')
    ).outerjoin(Job, City.id == Job.city_id)\
     .group_by(City.id, City.name)

    if search:
        query = query.filter(City.name.ilike(f'%{search}%'))

    items = query.order_by(func.count(Job.id).desc()).all()

    return jsonify({
        "data": [
            {"id": c.id, "name": c.name, "job_count": c.job_count}
            for c in items
        ]
    }), 200
