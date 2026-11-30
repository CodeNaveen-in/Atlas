from app import db


class DayPlan(db.Model):
    __tablename__ = 'day_plans'

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False, index=True)
    day_number = db.Column(db.Integer, nullable=False)
    date = db.Column(db.Date)
    theme = db.Column(db.String(255))
    phase_name = db.Column(db.String(50))

    tasks = db.relationship('Task', backref='day_plan', lazy='dynamic',
                            cascade='all, delete-orphan', order_by='Task.id')

    __table_args__ = (
        db.UniqueConstraint('project_id', 'day_number', name='uq_project_day'),
    )

    def to_dict(self, include_tasks: bool = True) -> dict:
        result = {
            'id': self.id,
            'project_id': self.project_id,
            'day_number': self.day_number,
            'date': self.date.isoformat() if self.date else None,
            'theme': self.theme,
            'phase_name': self.phase_name,
        }
        if include_tasks:
            result['tasks'] = [t.to_dict() for t in self.tasks.all()]
        return result

    def __repr__(self):
        return f'<DayPlan Day {self.day_number}>'
