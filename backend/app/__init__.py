from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import os
from config import FRONTEND_ORIGINS, FRONTEND_ORIGIN_PATTERN

db = SQLAlchemy()
__all__ = ['create_app', 'db', 'FRONTEND_ORIGINS', 'FRONTEND_ORIGIN_PATTERN']


def create_app():
    app = Flask(__name__)
    app.config.from_object('config.Config')
    if os.environ.get('FLASK_ENV') == 'production' and app.config['SECRET_KEY'] == 'atlas-local-development-key-change-before-deploy':
        raise RuntimeError('Set a unique SECRET_KEY before running Atlas in production.')

    # Ensure data directory exists
    data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
    os.makedirs(data_dir, exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    CORS(
        app,
        resources={r"/api/*": {"origins": [*FRONTEND_ORIGINS, *([FRONTEND_ORIGIN_PATTERN] if FRONTEND_ORIGIN_PATTERN else [])]}},
        supports_credentials=True,
        allow_headers=['Content-Type'],
        methods=['GET', 'POST', 'PATCH', 'PUT', 'DELETE', 'OPTIONS'],
        vary_header=True,
    )

    @app.before_request
    def protect_cookie_writes():
        # Browsers attach Origin to fetch/XHR writes; reject cross-site writes to
        # cookie-authenticated APIs. This is a lightweight CSRF boundary.
        from flask import request, jsonify
        if request.method in {'POST', 'PATCH', 'PUT', 'DELETE'} and request.path.startswith('/api/'):
            origin = request.headers.get('Origin')
            allowed = {value.rstrip('/') for value in FRONTEND_ORIGINS}
            if origin and origin.rstrip('/') not in allowed and not (
                FRONTEND_ORIGIN_PATTERN and FRONTEND_ORIGIN_PATTERN.fullmatch(origin.rstrip('/'))
            ):
                return jsonify({'success': False, 'message': 'Request origin is not allowed'}), 403

    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.projects import projects_bp
    from app.routes.roadmap import roadmap_bp
    from app.routes.tasks import tasks_bp
    from app.routes.analytics import analytics_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(projects_bp)
    app.register_blueprint(roadmap_bp)
    app.register_blueprint(tasks_bp)
    app.register_blueprint(analytics_bp)

    # Create tables (without dropping existing ones)
    with app.app_context():
        from app.models import user, project, day_plan, task, daily_progress, project_review
        db.create_all()

    return app
