"""Flask application factory."""

import os

from flask import Flask, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate

from config import Config, config_by_name

# Extensions — instantiated here so models/routes can import them
db = SQLAlchemy()
jwt = JWTManager()
migrate = Migrate()

# Import models so they are registered with SQLAlchemy db.metadata
import models



def create_app(config_name: str | None = None) -> Flask:
    """Create and configure the Flask application.

    Args:
        config_name: One of 'development', 'production', 'testing'.
                     Defaults to the FLASK_ENV environment variable.

    Returns:
        Configured Flask app instance.
    """
    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config_by_name.get(config_name, Config))

    # --- Initialise extensions ---
    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)

    # --- CORS — allow the Next.js frontend ---
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # ------------------------------------------------------------------
    # Health-check route
    # ------------------------------------------------------------------
    @app.route("/health")
    def health():
        """Basic liveness probe."""
        return jsonify({"status": "ok"}), 200

    @app.route("/health/db")
    def health_db():
        """Database connectivity check."""
        try:
            db.session.execute(db.text("SELECT 1"))
            return jsonify({"status": "ok", "database": "connected"}), 200
        except Exception as e:
            return jsonify({
                "status": "error",
                "database": "disconnected",
                "error": str(e),
            }), 503

    # Test routes for Auth (JWT and role validation)
    from flask_jwt_extended import jwt_required
    from auth.decorators import role_required

    @app.route("/api/test/protected")
    @jwt_required()
    def test_protected():
        """Route to test basic JWT protection."""
        return jsonify({"data": {"message": "Access granted"}}), 200

    @app.route("/api/test/admin")
    @role_required("admin")
    def test_admin():
        """Route to test admin role restriction."""
        return jsonify({"data": {"message": "Welcome Admin"}}), 200

    # ------------------------------------------------------------------
    # Register blueprints (added in later phases)
    # ------------------------------------------------------------------
    from routes.auth import auth_bp
    from routes.admin import admin_bp
    from routes.jobs import jobs_bp
    from routes.stats import stats_bp
    from routes.skills import skills_bp
    from routes.cities import cities_bp
    from routes.predict import predict_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(jobs_bp)
    app.register_blueprint(stats_bp)
    app.register_blueprint(skills_bp)
    app.register_blueprint(cities_bp)
    app.register_blueprint(predict_bp)

    # ------------------------------------------------------------------
    # Global error handlers — uniform JSON response format
    # ------------------------------------------------------------------
    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({"error": {"code": "BAD_REQUEST", "message": str(e)}}), 400

    @app.errorhandler(401)
    def unauthorized(e):
        return jsonify({"error": {"code": "UNAUTHORIZED", "message": "Authentication required"}}), 401

    @app.errorhandler(403)
    def forbidden(e):
        return jsonify({"error": {"code": "FORBIDDEN", "message": "Insufficient permissions"}}), 403

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": {"code": "NOT_FOUND", "message": "Resource not found"}}), 404

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({"error": {"code": "INTERNAL_ERROR", "message": "An internal error occurred"}}), 500

    return app


# ------------------------------------------------------------------
# Run with `python app.py` for local development
# ------------------------------------------------------------------
if __name__ == "__main__":
    application = create_app()
    application.run(host="0.0.0.0", port=5000, debug=True)
