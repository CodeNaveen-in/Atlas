from flask import Blueprint, request
from datetime import datetime, timezone
from app import db
from app.models.task import Task
from app.models.day_plan import DayPlan
from app.models.project import Project
from app.models.daily_progress import DailyProgress
from app.utils.auth import login_required, get_current_user, api_response

tasks_bp = Blueprint('tasks', __name__, url_prefix='/api/tasks')


@tasks_bp.route('/<int:task_id>/completion', methods=['PATCH'])
@login_required
def toggle_completion(task_id):
    user = get_current_user()

    # Find task and verify ownership
    task = db.session.get(Task, task_id)
    if not task:
        return api_response(False, message='Task not found', status_code=404)

    day_plan = db.session.get(DayPlan, task.day_plan_id)
    if not day_plan:
        return api_response(False, message='Day plan not found', status_code=404)

    project = Project.query.filter_by(id=day_plan.project_id, user_id=user.id).first()
    if not project:
        return api_response(False, message='Unauthorized', status_code=403)

    data = request.get_json()
    if data is None:
        return api_response(False, message='Request body is required', status_code=400)

    is_completed = data.get('is_completed')
    if is_completed is None:
        return api_response(False, message='is_completed field is required', status_code=400)

    if not isinstance(is_completed, bool):
        return api_response(False, message='is_completed must be true or false', status_code=400)
    task.is_completed = is_completed
    task.completed_at = datetime.now(timezone.utc) if task.is_completed else None

    day_tasks = day_plan.tasks.all()
    completed_count = sum(1 for item in day_tasks if item.is_completed)
    total_count = len(day_tasks)
    progress = DailyProgress.query.filter_by(project_id=project.id, day_number=day_plan.day_number).first()
    if progress is None:
        progress = DailyProgress(project_id=project.id, day_number=day_plan.day_number, date=day_plan.date)
        db.session.add(progress)
    progress.completed_tasks = completed_count
    progress.total_tasks = total_count
    progress.completion_percentage = round(completed_count / total_count * 100, 1) if total_count else 0

    db.session.commit()

    return api_response(True, data={'task': task.to_dict()}, message='Task updated')
