import os
import joblib
import pandas as pd

MODELS_DIR = os.path.join(os.path.dirname(__file__), 'models')

# Global variables to cache models in memory
_salary_model = None
_category_model = None
_seniority_model = None

def load_models():
    """Load joblib models if not already loaded."""
    global _salary_model, _category_model, _seniority_model
    
    salary_path = os.path.join(MODELS_DIR, 'salary_model.joblib')
    category_path = os.path.join(MODELS_DIR, 'category_model.joblib')
    seniority_path = os.path.join(MODELS_DIR, 'seniority_model.joblib')
    
    if not (os.path.exists(salary_path) and os.path.exists(category_path) and os.path.exists(seniority_path)):
        raise FileNotFoundError(
            "Les modèles de Machine Learning ne sont pas encore entraînés. "
            "Veuillez exécuter 'python ml/train.py' d'abord."
        )
        
    if _salary_model is None:
        _salary_model = joblib.load(salary_path)
    if _category_model is None:
        _category_model = joblib.load(category_path)
    if _seniority_model is None:
        _seniority_model = joblib.load(seniority_path)

def predict(city: str, skills: list, contract_type: str, title: str):
    """
    Predict job category, seniority level, and estimated average salary based on inputs.
    
    Args:
        city (str): Name of the city
        skills (list of str): List of skill names
        contract_type (str): Type of employment contract
        title (str): Job title
        
    Returns:
        dict: {
            "salary_estimated": float,
            "category": str,
            "seniority": str
        }
    """
    # 1. Load models
    load_models()
    
    # Preprocess skills into a space-separated string of clean tokens
    skills_clean = [s.replace(' ', '_').lower() for s in skills]
    skills_str = ' '.join(skills_clean)
    
    # 2. Predict Category and Seniority
    class_df = pd.DataFrame([{
        'title': title,
        'skills_str': skills_str
    }])
    
    pred_category = _category_model.predict(class_df)[0]
    pred_seniority = _seniority_model.predict(class_df)[0]
    
    # 3. Predict Salary
    sal_df = pd.DataFrame([{
        'city': city,
        'contract_type': contract_type,
        'category': pred_category,
        'seniority': pred_seniority,
        'skills_str': skills_str
    }])
    
    pred_salary = _salary_model.predict(sal_df)[0]
    
    return {
        "salary_estimated": round(float(pred_salary), 2),
        "category": pred_category,
        "seniority": pred_seniority
    }
