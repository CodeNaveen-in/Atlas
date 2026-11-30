from app import db


class DailyProgress(db.Model):
    __tablename__ = 'daily_progress'

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False, index=True)
    day_number = db.Column(db.Integer, nullable=False)
    date = db.Column(db.Date)
    completed_tasks = db.Column(db.Integer, default=0)
    total_tasks = db.Column(db.Integer, default=0)
    completion_percentage = db.Column(db.Float, default=0.0)

    __table_args__ = (
        db.UniqueConstraint('project_id', 'day_number', name='uq_progress_project_day'),
    )

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'project_id': self.project_id,
            'day_number': self.day_number,
            'date': self.date.isoformat() if self.date else None,
            'completed_tasks': self.completed_tasks,
            'total_tasks': self.total_tasks,
            'completion_percentage': self.completion_percentage
        }

    def __repr__(self):
        return f'<DailyProgress Day {self.day_number}>'
