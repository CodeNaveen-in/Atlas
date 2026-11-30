from flask import Blueprint, request
from datetime import timedelta
from app import db
from app.models.project import Project
from app.models.day_plan import DayPlan
from app.models.task import Task
from app.services.roadmap_generator import RoadmapGenerator
from app.utils.auth import login_required, get_current_user, api_response

roadmap_bp = Blueprint('roadmap', __name__, url_prefix='/api/projects')


@roadmap_bp.route('/<int:project_id>/generate-roadmap', methods=['POST'])
@login_required
def generate_roadmap(project_id):
    user = get_current_user()
    project = Project.query.filter_by(id=project_id, user_id=user.id).first()
    if not project:
        return api_response(False, message='Project not found', status_code=404)

    # Check if roadmap already exists
    existing = DayPlan.query.filter_by(project_id=project.id).count()
    if existing > 0:
        return api_response(False, message='Roadmap already exists for this project. Delete the project to regenerate.', status_code=409)

    # Generate roadmap
    generator = RoadmapGenerator(
        category=project.category,
        title=project.title,
        goal_description=project.description or '',
        current_level=project.current_level,
        desired_outcome=project.desired_outcome or '',
        daily_available_minutes=project.daily_available_minutes,
        difficulty=project.difficulty,
    )

    roadmap_data = generator.generate()

    # Save to database
    for day_data in roadmap_data:
        day_date = project.start_date + timedelta(days=day_data['day_number'] - 1) if project.start_date else None

        day_plan = DayPlan(
            project_id=project.id,
            day_number=day_data['day_number'],
            date=day_date,
            theme=day_data['theme'],
            phase_name=day_data['phase_name'],
        )
        db.session.add(day_plan)
        db.session.flush()  # Get the ID

        for task_data in day_data['tasks']:
            task = Task(
                day_plan_id=day_plan.id,
                title=task_data['title'],
                description=task_data['description'],
                estimated_minutes=task_data['estimated_minutes'],
                is_completed=False,
            )
            db.session.add(task)

    db.session.commit()

    # Return full roadmap
    return _get_roadmap_response(project.id)


@roadmap_bp.route('/<int:project_id>/roadmap', methods=['GET'])
@login_required
def get_roadmap(project_id):
    user = get_current_user()
    project = Project.query.filter_by(id=project_id, user_id=user.id).first()
    if not project:
        return api_response(False, message='Project not found', status_code=404)

    return _get_roadmap_response(project.id)


@roadmap_bp.route('/<int:project_id>/roadmap/<int:day_number>', methods=['GET'])
@login_required
def get_roadmap_day(project_id, day_number):
    user = get_current_user()
    project = Project.query.filter_by(id=project_id, user_id=user.id).first()
    if not project:
        return api_response(False, message='Project not found', status_code=404)

    if day_number < 1 or day_number > 30:
        return api_response(False, message='Day number must be between 1 and 30', status_code=400)

    day_plan = DayPlan.query.filter_by(project_id=project.id, day_number=day_number).first()
    if not day_plan:
        return api_response(False, message='Day plan not found', status_code=404)

    return api_response(True, data={'day_plan': day_plan.to_dict()})


def _get_roadmap_response(project_id):
    day_plans = DayPlan.query.filter_by(project_id=project_id).order_by(DayPlan.day_number).all()
    if not day_plans:
        return api_response(True, data={'roadmap': [], 'total_days': 0})

    roadmap = [dp.to_dict() for dp in day_plans]
    return api_response(True, data={
        'roadmap': roadmap,
        'total_days': len(roadmap),
    })
