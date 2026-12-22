from app import db

class City(db.Model):
    __tablename__ = 'cities'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

    # Relationship to jobs
    jobs = db.relationship('Job', backref='city', lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name
        }
