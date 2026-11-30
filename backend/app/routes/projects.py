from flask import Blueprint, request
from datetime import date, timedelta
from app import db
from app.models.project import Project
from app.models.day_plan import DayPlan
from app.models.task import Task
from app.utils.auth import login_required, get_current_user, api_response

projects_bp = Blueprint('projects', __name__, url_prefix='/api/projects')


@projects_bp.route('', methods=['GET'])
@login_required
def list_projects():
    user = get_current_user()
    status_filter = request.args.get('status')

    query = Project.query.filter_by(user_id=user.id)
    if status_filter:
        query = query.filter_by(status=status_filter)

    projects = query.order_by(Project.created_at.desc()).all()

    result = []
    today = date.today()
    for p in projects:
        pdata = p.to_dict()
        # Add progress info
        total = Task.query.join(DayPlan).filter(DayPlan.project_id == p.id).count()
        completed = Task.query.join(DayPlan).filter(
            DayPlan.project_id == p.id, Task.is_completed == True
        ).count()
        pdata['progress'] = round((completed / total * 100) if total > 0 else 0, 1)
        pdata['completed_tasks'] = completed
        pdata['total_tasks'] = total
        if p.start_date:
            pdata['current_day'] = min(max((today - p.start_date).days + 1, 1), 30)
        else:
            pdata['current_day'] = 1
        pdata['has_roadmap'] = DayPlan.query.filter_by(project_id=p.id).count() > 0
        result.append(pdata)

    return api_response(True, data={'projects': result})


@projects_bp.route('', methods=['POST'])
@login_required
def create_project():
    user = get_current_user()
    data = request.get_json()
    if not data:
        return api_response(False, message='Request body is required', status_code=400)

    title = (data.get('title') or '').strip()
    category = (data.get('category') or '').strip().lower()
    description = (data.get('description') or '').strip()
    current_level = (data.get('current_level') or 'beginner').strip().lower()
    desired_outcome = (data.get('desired_outcome') or '').strip()
    daily_available_minutes = data.get('daily_available_minutes', 60)
    difficulty = (data.get('difficulty') or 'gradual').strip().lower()

    # Validation
    if not title:
        return api_response(False, message='Project title is required', status_code=400)
    if len(title) > 255:
        return api_response(False, message='Project title must be 255 characters or fewer', status_code=400)
    if len(description) > 5000 or len(desired_outcome) > 2000:
        return api_response(False, message='Goal description or desired outcome is too long', status_code=400)
    if not category or category not in Project.VALID_CATEGORIES:
        return api_response(False, message=f'Invalid category. Must be one of: {", ".join(Project.VALID_CATEGORIES)}', status_code=400)
    if current_level not in Project.VALID_LEVELS:
        return api_response(False, message=f'Invalid level. Must be one of: {", ".join(Project.VALID_LEVELS)}', status_code=400)
    if difficulty not in Project.VALID_DIFFICULTIES:
        return api_response(False, message=f'Invalid difficulty. Must be one of: {", ".join(Project.VALID_DIFFICULTIES)}', status_code=400)

    try:
        daily_available_minutes = int(daily_available_minutes)
    except (TypeError, ValueError):
        return api_response(False, message='Daily availability must be a whole number of minutes', status_code=400)
    if daily_available_minutes < 15 or daily_available_minutes > 480:
        return api_response(False, message='Daily availability must be between 15 and 480 minutes', status_code=400)

    today = date.today()
    project = Project(
        user_id=user.id,
        category=category,
        title=title,
        description=description,
        current_level=current_level,
        desired_outcome=desired_outcome,
        daily_available_minutes=daily_available_minutes,
        difficulty=difficulty,
        start_date=today,
        end_date=today + timedelta(days=29),
        status='active'
    )

    db.session.add(project)
    db.session.commit()

    return api_response(True, data={'project': project.to_dict()}, message='Project created successfully', status_code=201)


@projects_bp.route('/<int:project_id>', methods=['GET'])
@login_required
def get_project(project_id):
    user = get_current_user()
    project = Project.query.filter_by(id=project_id, user_id=user.id).first()
    if not project:
        return api_response(False, message='Project not found', status_code=404)

    pdata = project.to_dict()
    today = date.today()
    total = Task.query.join(DayPlan).filter(DayPlan.project_id == project.id).count()
    completed = Task.query.join(DayPlan).filter(
        DayPlan.project_id == project.id, Task.is_completed == True
    ).count()
    pdata['progress'] = round((completed / total * 100) if total > 0 else 0, 1)
    pdata['completed_tasks'] = completed
    pdata['total_tasks'] = total
    if project.start_date:
        pdata['current_day'] = min(max((today - project.start_date).days + 1, 1), 30)
    else:
        pdata['current_day'] = 1
    pdata['has_roadmap'] = DayPlan.query.filter_by(project_id=project.id).count() > 0

    return api_response(True, data={'project': pdata})


@projects_bp.route('/<int:project_id>', methods=['PATCH'])
@login_required
def update_project(project_id):
    user = get_current_user()
    project = Project.query.filter_by(id=project_id, user_id=user.id).first()
    if not project:
        return api_response(False, message='Project not found', status_code=404)

    data = request.get_json()
    if not data:
        return api_response(False, message='Request body is required', status_code=400)

    # Only allow status updates
    new_status = data.get('status')
    if new_status:
        if new_status not in Project.VALID_STATUSES:
            return api_response(False, message=f'Invalid status. Must be one of: {", ".join(Project.VALID_STATUSES)}', status_code=400)
        project.status = new_status

    db.session.commit()
    return api_response(True, data={'project': project.to_dict()}, message='Project updated')


@projects_bp.route('/<int:project_id>', methods=['DELETE'])
@login_required
def delete_project(project_id):
    user = get_current_user()
    project = Project.query.filter_by(id=project_id, user_id=user.id).first()
    if not project:
        return api_response(False, message='Project not found', status_code=404)

    db.session.delete(project)
    db.session.commit()
    return api_response(True, message='Project deleted successfully')
