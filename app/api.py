from flask import Blueprint, request, jsonify
from . import db
from .models import NGO, Event, Participation
from flask_jwt_extended import jwt_required, get_jwt_identity
from .auth import role_required

api_bp = Blueprint('api', __name__)

@api_bp.route('/ngos', methods=['POST'])
@jwt_required()
@role_required('admin','ngo')
def create_ngo():
    data = request.json
    ngo = NGO(name=data['name'], description=data.get('description'), contact_email=data.get('contact_email'))
    db.session.add(ngo)
    db.session.commit()
    return jsonify(id=ngo.id), 201

@api_bp.route('/ngos', methods=['GET'])
def list_ngos():
    ngos = NGO.query.all()
    return jsonify([{'id': n.id, 'name': n.name, 'description': n.description} for n in ngos])

@api_bp.route('/events', methods=['POST'])
@jwt_required()
@role_required('admin','ngo')
def create_event():
    data = request.json
    event = Event(title=data['title'], description=data.get('description'), date=data['date'], location=data.get('location'), ngo_id=data['ngo_id'], capacity=data.get('capacity',0))
    db.session.add(event)
    db.session.commit()
    return jsonify(id=event.id), 201

@api_bp.route('/events', methods=['GET'])
def list_events():
    events = Event.query.all()
    return jsonify([{'id': e.id, 'title': e.title, 'date': e.date.isoformat(), 'ngo': e.ngo.name} for e in events])

@api_bp.route('/events/<int:event_id>/participate', methods=['POST'])
@jwt_required()
def participate(event_id):
    identity = get_jwt_identity()
    user_id = identity['id']
    if Participation.query.filter_by(user_id=user_id, event_id=event_id).first():
        return jsonify(msg='Already registered'), 400
    p = Participation(user_id=user_id, event_id=event_id)
    db.session.add(p)
    db.session.commit()
    return jsonify(id=p.id), 201