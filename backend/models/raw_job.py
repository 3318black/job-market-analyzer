from datetime import datetime
from app import db

class RawJob(db.Model):
    __tablename__ = 'raw_jobs'

    id = db.Column(db.Integer, primary_key=True)
    source = db.Column(db.String(50), nullable=False) # 'infojobs' | 'indeed'
    raw_payload = db.Column(db.JSON, nullable=False)
    collected_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {
            "id": self.id,
            "source": self.source,
            "raw_payload": self.raw_payload,
            "collected_at": self.collected_at.isoformat() if self.collected_at else None,
            "processed": self.processed
        }
