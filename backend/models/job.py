from datetime import datetime
from app import db
from models.skill import job_skills

class Job(db.Model):
    __tablename__ = 'jobs'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    company = db.Column(db.String(255))
    city_id = db.Column(db.Integer, db.ForeignKey('cities.id'), nullable=True)
    salary_min = db.Column(db.Numeric, nullable=True)
    salary_max = db.Column(db.Numeric, nullable=True)
    contract_type = db.Column(db.String(50), nullable=True)
    category = db.Column(db.String(50), nullable=True) # 'data_scientist' | 'data_analyst' | 'data_engineer' | 'autre'
    seniority = db.Column(db.String(20), nullable=True) # 'junior' | 'mid' | 'senior'
    source = db.Column(db.String(50), nullable=True)
    source_url = db.Column(db.String(500), nullable=True)
    published_at = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    skills = db.relationship('Skill', secondary=job_skills, backref=db.backref('jobs', lazy='dynamic'), lazy='subquery')

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "company": self.company,
            "city": self.city.name if self.city else None,
            "salary_min": float(self.salary_min) if self.salary_min is not None else None,
            "salary_max": float(self.salary_max) if self.salary_max is not None else None,
            "contract_type": self.contract_type,
            "category": self.category,
            "seniority": self.seniority,
            "source": self.source,
            "source_url": self.source_url,
            "published_at": self.published_at.isoformat() if self.published_at else None,
            "skills": [skill.name for skill in self.skills],
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
