from flask import Blueprint, request, jsonify
from ml.predict import predict

predict_bp = Blueprint('predict', __name__, url_prefix='/api/predict')


@predict_bp.route('', methods=['POST'])
def run_prediction():
    """Predict category, seniority, and salary for a prospective job post.

    Expected JSON body:
        title (str): Job title (required)
        city (str): City name (required)
        skills (list of str): List of skills (required)
        contract_type (str): Employment type (optional, defaults to 'Indefinido')
    """
    body = request.get_json() or {}

    title = body.get('title')
    city = body.get('city')
    skills = body.get('skills')
    contract_type = body.get('contract_type', 'Indefinido')

    if not title or not city or skills is None:
        return jsonify({
            "error": {
                "code": "BAD_REQUEST",
                "message": "Les champs 'title', 'city' et 'skills' sont obligatoires."
            }
        }), 400

    if not isinstance(skills, list):
        return jsonify({
            "error": {
                "code": "BAD_REQUEST",
                "message": "Le champ 'skills' doit être une liste de chaînes de caractères."
            }
        }), 400

    try:
        results = predict(
            city=city,
            skills=skills,
            contract_type=contract_type,
            title=title
        )
        return jsonify({
            "data": results
        }), 200
    except FileNotFoundError as e:
        return jsonify({
            "error": {
                "code": "INTERNAL_ERROR",
                "message": str(e)
            }
        }), 500
    except Exception as e:
        return jsonify({
            "error": {
                "code": "INTERNAL_ERROR",
                "message": f"Erreur lors de la prédiction : {str(e)}"
            }
        }), 500
