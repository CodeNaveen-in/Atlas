from datetime import datetime, timezone
from app import db


class ProjectReview(db.Model):
    __tablename__ = 'project_reviews'

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False, index=True)
    overall_completion = db.Column(db.Float, default=0.0)
    best_performing_week = db.Column(db.Integer)
    total_completed_tasks = db.Column(db.Integer, default=0)
    total_tasks = db.Column(db.Integer, default=0)
    review_summary = db.Column(db.Text)
    suggestions = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'project_id': self.project_id,
            'overall_completion': self.overall_completion,
            'best_performing_week': self.best_performing_week,
            'total_completed_tasks': self.total_completed_tasks,
            'total_tasks': self.total_tasks,
            'review_summary': self.review_summary,
            'suggestions': self.suggestions,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f'<ProjectReview Project {self.project_id}>'
