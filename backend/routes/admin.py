from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from auth.decorators import role_required
from services.scraper_infojobs import InfoJobsScraper

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

@admin_bp.route('/collect', methods=['POST'])
@role_required('admin')
def collect_jobs():
    """Trigger the InfoJobs scraper manually. Restricted to admins."""
    try:
        scraper = InfoJobsScraper()
        count = scraper.run()
        return jsonify({
            "data": {
                "message": "Scrape completed successfully",
                "collected_jobs_count": count
            }
        }), 200
    except Exception as e:
        return jsonify({
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": f"Scraping failed: {str(e)}"
            }
        }), 500
