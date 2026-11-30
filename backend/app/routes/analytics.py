from flask import Blueprint
from app.models.project import Project
from app.services.analytics_service import AnalyticsService
from app.utils.auth import login_required, get_current_user, api_response

analytics_bp = Blueprint('analytics', __name__, url_prefix='/api')


@analytics_bp.route('/projects/<int:project_id>/analytics', methods=['GET'])
@login_required
def project_analytics(project_id):
    user = get_current_user()
    project = Project.query.filter_by(id=project_id, user_id=user.id).first()
    if not project:
        return api_response(False, message='Project not found', status_code=404)

    analytics = AnalyticsService.get_project_analytics(project_id)
    return api_response(True, data={'analytics': analytics})


@analytics_bp.route('/projects/<int:project_id>/review', methods=['GET'])
@login_required
def project_review(project_id):
    user = get_current_user()
    project = Project.query.filter_by(id=project_id, user_id=user.id).first()
    if not project:
        return api_response(False, message='Project not found', status_code=404)

    review = AnalyticsService.get_project_review(project_id)
    return api_response(True, data={'review': review})


@analytics_bp.route('/dashboard/summary', methods=['GET'])
@login_required
def dashboard_summary():
    user = get_current_user()
    summary = AnalyticsService.get_dashboard_summary(user.id)
    return api_response(True, data={'summary': summary})
