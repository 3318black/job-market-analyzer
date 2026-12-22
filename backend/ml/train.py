import os
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.metrics import mean_absolute_error, classification_report, accuracy_score

from app import create_app, db
from models.job import Job

# Define models save path
MODELS_DIR = os.path.join(os.path.dirname(__file__), 'models')
os.makedirs(MODELS_DIR, exist_ok=True)

def load_data():
    """Load clean jobs from SQLite database and return a Pandas DataFrame."""
    app = create_app()
    with app.app_context():
        jobs = Job.query.all()
        records = []
        for j in jobs:
            records.append({
                'id': j.id,
                'title': j.title,
                'company': j.company or 'Inconnu',
                'city': j.city.name if j.city else 'Espagne',
                'contract_type': j.contract_type or 'Indefinido',
                'salary_min': float(j.salary_min) if j.salary_min is not None else None,
                'salary_max': float(j.salary_max) if j.salary_max is not None else None,
                'category': j.category or 'autre',
                'seniority': j.seniority or 'mid',
                'skills_str': ' '.join(s.name.replace(' ', '_').lower() for s in j.skills)
            })
        return pd.DataFrame(records)

def train_salary_model(df):
    """Train regression model to estimate job salaries."""
    print("--- Training Salary Model ---")
    # Filter jobs with salary information
    df_sal = df[df['salary_min'].notnull() & df['salary_max'].notnull()].copy()
    df_sal['salary_avg'] = (df_sal['salary_min'] + df_sal['salary_max']) / 2
    
    if len(df_sal) < 10:
        print("Not enough data to train salary model.")
        return
        
    X = df_sal[['city', 'contract_type', 'category', 'seniority', 'skills_str']]
    y = df_sal['salary_avg']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Preprocessor
    preprocessor = ColumnTransformer(
        transformers=[
            ('cat', OneHotEncoder(handle_unknown='ignore'), ['city', 'contract_type', 'category', 'seniority']),
            ('skills', CountVectorizer(binary=True), 'skills_str')
        ]
    )
    
    pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('regressor', RandomForestRegressor(n_estimators=100, random_state=42))
    ])
    
    pipeline.fit(X_train, y_train)
    
    # Evaluation
    preds = pipeline.predict(X_test)
    mae = mean_absolute_error(y_test, preds)
    print(f"Salary Model MAE: {mae:.2f} €")
    
    # Save model
    joblib.dump(pipeline, os.path.join(MODELS_DIR, 'salary_model.joblib'))
    print("Salary model saved.")
    return mae

def train_classification_model(df, target, model_name):
    """Train classification model for post category or seniority level."""
    print(f"--- Training Classifier for {target} ---")
    X = df[['title', 'skills_str']]
    y = df[target]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('title_tfidf', TfidfVectorizer(max_features=200), 'title'),
            ('skills_count', CountVectorizer(binary=True), 'skills_str')
        ]
    )
    
    pipeline = Pipeline(steps=[
        ('preprocessor', preprocessor),
        ('classifier', RandomForestClassifier(n_estimators=100, random_state=42))
    ])
    
    pipeline.fit(X_train, y_train)
    
    # Evaluation
    preds = pipeline.predict(X_test)
    acc = accuracy_score(y_test, preds)
    print(f"Accuracy for {target}: {acc:.4f}")
    print(classification_report(y_test, preds))
    
    # Save model
    joblib.dump(pipeline, os.path.join(MODELS_DIR, f'{model_name}.joblib'))
    print(f"Classifier saved: {model_name}.joblib")
    return acc

def main():
    print("Loading data from database...")
    df = load_data()
    print(f"Total jobs loaded: {len(df)}")
    
    if len(df) == 0:
        print("Database is empty. Please run scraper and ETL first.")
        return
        
    # 1. Salary model
    mae = train_salary_model(df)
    
    # 2. Category model
    cat_acc = train_classification_model(df, 'category', 'category_model')
    
    # 3. Seniority model
    sen_acc = train_classification_model(df, 'seniority', 'seniority_model')
    
    print("\n--- Training Complete ---")
    print("Models saved successfully in ml/models/")

if __name__ == '__main__':
    main()
