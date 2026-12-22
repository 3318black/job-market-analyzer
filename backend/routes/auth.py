import re
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token
from werkzeug.security import generate_password_hash, check_password_hash

from app import db
from models.user import User

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

EMAIL_REGEX = re.compile(r"[^@]+@[^@]+\.[^@]+")

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user."""
    data = request.get_json() or {}
    email = data.get('email')
    password = data.get('password')

    # Basic validations
    if not email or not password:
        return jsonify({
            "error": {
                "code": "BAD_REQUEST",
                "message": "Email and password are required"
            }
        }), 400

    email = email.strip().lower()
    if not EMAIL_REGEX.match(email):
        return jsonify({
            "error": {
                "code": "BAD_REQUEST",
                "message": "Invalid email address format"
            }
        }), 400

    if len(password) < 6:
        return jsonify({
            "error": {
                "code": "BAD_REQUEST",
                "message": "Password must be at least 6 characters long"
            }
        }), 400

    # Check if user already exists
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return jsonify({
            "error": {
                "code": "BAD_REQUEST",
                "message": "An account with this email already exists"
            }
        }), 400

    # Create new user
    hashed_password = generate_password_hash(password)
    new_user = User(
        email=email,
        password_hash=hashed_password,
        role='user' # Default role
    )

    try:
        db.session.add(new_user)
        db.session.commit()
        return jsonify({
            "data": new_user.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": f"Could not create user: {str(e)}"
            }
        }), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """Authenticate user and return JWT tokens."""
    data = request.get_json() or {}
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({
            "error": {
                "code": "BAD_REQUEST",
                "message": "Email and password are required"
            }
        }), 400

    email = email.strip().lower()
    user = User.query.filter_by(email=email).first()

    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({
            "error": {
                "code": "UNAUTHORIZED",
                "message": "Invalid email or password"
            }
        }), 401

    # Generate tokens, embedding user role in the access token claims
    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={"role": user.role}
    )
    refresh_token = create_refresh_token(
        identity=str(user.id)
    )

    return jsonify({
        "data": {
            "access_token": access_token,
            "refresh_token": refresh_token,
            # Le front lit l'email et le rôle ici pour ouvrir la session.
            "user": user.to_dict()
        }
    }), 200
