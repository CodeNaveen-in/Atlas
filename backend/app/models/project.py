from datetime import datetime, timezone, date, timedelta
from app import db


class Project(db.Model):
    __tablename__ = 'projects'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    category = db.Column(db.String(50), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    current_level = db.Column(db.String(50), default='beginner')
    desired_outcome = db.Column(db.Text)
    daily_available_minutes = db.Column(db.Integer, default=60)
    difficulty = db.Column(db.String(50), default='gradual')
    start_date = db.Column(db.Date, default=date.today)
    end_date = db.Column(db.Date)
    status = db.Column(db.String(20), default='active')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    day_plans = db.relationship('DayPlan', backref='project', lazy='dynamic',
                                cascade='all, delete-orphan', order_by='DayPlan.day_number')
    daily_progress = db.relationship('DailyProgress', backref='project', lazy='dynamic',
                                    cascade='all, delete-orphan')
    reviews = db.relationship('ProjectReview', backref='project', lazy='dynamic',
                              cascade='all, delete-orphan')

    VALID_CATEGORIES = ['academic', 'health', 'social', 'content', 'spirituality', 'custom']
    VALID_LEVELS = ['beginner', 'intermediate', 'advanced']
    VALID_DIFFICULTIES = ['gradual', 'moderate', 'intense']
    VALID_STATUSES = ['active', 'paused', 'completed', 'archived']

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'user_id': self.user_id,
            'category': self.category,
            'title': self.title,
            'description': self.description,
            'current_level': self.current_level,
            'desired_outcome': self.desired_outcome,
            'daily_available_minutes': self.daily_available_minutes,
            'difficulty': self.difficulty,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f'<Project {self.title}>'
