from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt, verify_jwt_in_request

def role_required(required_role):
    """Decorator to restrict route access to users with a specific role.
    
    This decorator requires a valid JWT. The user's role must match 
    the required_role string (e.g., 'admin').
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            # Verify that the JWT is present and valid
            verify_jwt_in_request()
            
            # Extract claims from the JWT
            claims = get_jwt()
            user_role = claims.get("role")
            
            if user_role != required_role:
                return jsonify({
                    "error": {
                        "code": "FORBIDDEN",
                        "message": f"Access forbidden: requires '{required_role}' role"
                    }
                }), 403
                
            return fn(*args, **kwargs)
        return wrapper
    return decorator
