from flask import Blueprint, request, session
from app import db
from app.models.user import User
from app.utils.auth import login_required, get_current_user, validate_email, api_response

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data:
        return api_response(False, message='Request body is required', status_code=400)

    full_name = (data.get('full_name') or '').strip()
    email = (data.get('email') or '').strip().lower()
    password = data.get('password') or ''
    confirm_password = data.get('confirm_password') or ''

    # Validation
    errors = []
    if not full_name:
        errors.append('Full name is required')
    if len(full_name) > 150:
        errors.append('Full name is too long')
    if not email:
        errors.append('Email is required')
    elif not validate_email(email):
        errors.append('Invalid email format')
    if not password:
        errors.append('Password is required')
    elif len(password) < 8:
        errors.append('Password must be at least 8 characters')
    if password != confirm_password:
        errors.append('Passwords do not match')

    if errors:
        return api_response(False, message=errors[0], status_code=400)

    # Check for duplicate email
    existing = User.query.filter_by(email=email).first()
    if existing:
        return api_response(False, message='An account with this email already exists', status_code=409)

    # Create user
    user = User(full_name=full_name, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    # Set session
    session.clear()
    session['user_id'] = user.id
    session.permanent = True

    return api_response(True, data={'user': user.to_dict()}, message='Registration successful', status_code=201)


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data:
        return api_response(False, message='Request body is required', status_code=400)

    email = (data.get('email') or '').strip().lower()
    password = data.get('password') or ''

    if not email or not password:
        return api_response(False, message='Email and password are required', status_code=400)

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return api_response(False, message='Invalid email or password', status_code=401)

    session.clear()
    session['user_id'] = user.id
    session.permanent = True

    return api_response(True, data={'user': user.to_dict()}, message='Login successful')


@auth_bp.route('/logout', methods=['POST'])
def logout():
    session.pop('user_id', None)
    session.clear()
    return api_response(True, message='Logged out successfully')


@auth_bp.route('/me', methods=['GET'])
@login_required
def me():
    user = get_current_user()
    return api_response(True, data={'user': user.to_dict()})
