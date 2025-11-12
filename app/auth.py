from flask import Blueprint, request, jsonify
from . import db
from .models import User
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from functools import wraps
from flask_jwt_extended import verify_jwt_in_request, get_jwt

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.json
    if User.query.filter_by(email=data['email']).first():
        return jsonify(msg='Email already registered'), 400
    user = User(email=data['email'], name=data.get('name'), password_hash=generate_password_hash(data['password']), role=data.get('role','volunteer'))
    db.session.add(user)
    db.session.commit()
    return jsonify(msg='registered'), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(email=data['email']).first()
    if not user or not check_password_hash(user.password_hash, data['password']):
        return jsonify(msg='Bad credentials'), 401
    token = create_access_token(identity={'id': user.id, 'role': user.role})
    return jsonify(access_token=token), 200

def role_required(*roles):
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            role = claims.get('role') or claims.get('identity',{}).get('role')
            if role not in roles:
                return jsonify(msg='Forbidden'), 403
            return fn(*args, **kwargs)
        return decorator
    return wrapper