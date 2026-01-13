from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from flask_caching import Cache
from flask_jwt_extended import JWTManager, create_access_token, get_jwt_identity, verify_jwt_in_request
from datetime import datetime, timedelta
from functools import wraps
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///service_snap_db.db'
app.config['SECRET_KEY'] = 'service_snap'
app.config['JWT_SECRET_KEY'] = 'service_snap'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=8)

app.config["CACHE_TYPE"] = "redis"
app.config['CACHE_REDIS_HOST'] = "localhost"
app.config['CACHE_REDIS_PORT'] = 6379
app.config['CACHE_REDIS_DB'] = 0
app.config["CACHE_REDIS_URL"] = "redis://localhost:6379"  
app.config['CACHE_DEFAULT_TIMEOUT'] = 300

cache = Cache(app)
db = SQLAlchemy(app)
jwt = JWTManager(app)

app.app_context().push()

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    address = db.Column(db.String(200), nullable=True)
    user_type = db.Column(db.String(50), nullable=False)
    service_type = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=True)

    feedbacks = db.relationship('Feedback', backref='user', lazy=True)
    service_requests = db.relationship('ServiceRequest', backref='user', foreign_keys='ServiceRequest.user_id')
    service_professional_requests = db.relationship(
        'ServiceRequest', backref='service_professional', foreign_keys='ServiceRequest.service_professional_id'
    )

class Service(db.Model):
    __tablename__ = 'services'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    price = db.Column(db.Float, nullable=False)

    service_requests = db.relationship('ServiceRequest', backref='service', lazy=True, cascade='all, delete-orphan')

class Feedback(db.Model):
    __tablename__ = "feedbacks"
    id = db.Column(db.Integer, primary_key=True)
    service_professional_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    feedback_text = db.Column(db.Text, nullable=False)

class ServiceRequest(db.Model):
    __tablename__ = 'service_requests'
    id = db.Column(db.Integer, primary_key=True)
    service_id = db.Column(db.Integer, db.ForeignKey('services.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    service_professional_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    date_of_request = db.Column(db.DateTime, default=datetime.utcnow)
    date_of_completion = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(50), nullable=False, default='Pending')


def role_required(required_role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            try:
                # Verify if a JWT is present in the request
                verify_jwt_in_request()
                current_user = get_jwt_identity()
                
                # Check if user role is in required roles
                if current_user['user_type'] not in required_role:
                    return jsonify({'message': 'Unauthorized'}), 403

                return f(*args, **kwargs)

            except Exception:
                # Return custom error message when token is missing
                return jsonify({'message': 'Token is missing or invalid'}), 401

        return decorated_function
    return decorator


@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    user_type = data.get('user_type')

    if user_type not in ['customer', 'service professional']:
        return jsonify({'message': 'Invalid user type'}), 400

    hashed_password = generate_password_hash(data['password'])

    new_user = User(
        name=data['name'],
        email=data['email'],
        password=hashed_password,
        address=data.get('address'),
        user_type=user_type,
        service_type=data.get('service_type') if user_type == 'service professional' else None,
        status='Inactive' if user_type == 'service professional' else 'Active',
        description=data.get('description')
    )

    db.session.add(new_user)
    db.session.commit()
    return jsonify({'message': 'User registered successfully'}), 201


@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(email=data['email']).first()

    if user and check_password_hash(user.password, data['password']):
        if user.user_type == 'service professional' and user.status != 'Active':
            return jsonify({'message': 'Your account is inactive/blocked.'}), 400
        
        if user.user_type == 'customer' and user.status != 'Active':
            return jsonify({'message': 'Your account is blocked.'}), 400
                
        access_token = create_access_token(identity={'user_id': user.id, 'user_type': user.user_type})
        return jsonify({'message': 'Login successful', 'token': access_token, 'user_type': user.user_type}), 200

    return jsonify({'message': 'Invalid credentials'}), 401


@app.route('/api/services', methods=['GET'])
@role_required(['customer', 'admin'])
@cache.memoize(60)
def get_services():
    services = Service.query.all()
    services_data = [{
        'id': service.id,
        'name': service.name,
        'description': service.description,
        'price': service.price
    } for service in services]
    
    return jsonify(services_data), 200

@app.route('/api/services/<int:id>', methods=['GET'])
@role_required(['admin', 'customer'])  
@cache.memoize(60)
def get_service_by_id(id):
    service = Service.query.get_or_404(id)
    services_data = {
        'id': service.id,
        'name': service.name,
        'description': service.description,
        'price': service.price
    }
    return jsonify(services_data), 200

@app.route('/api/professionals')
@role_required(['customer'])
@cache.memoize(60)
def professional_details():
    professionals = User.query.filter_by(user_type = 'service professional').all()
    professionals_data = [{
        'id': professional.id,
        'name': professional.name,
        'service_type': professional.service_type,
        'description': professional.description,
    } for professional in professionals]

    return jsonify(professionals_data), 200
    
@app.route('/api/admin/dashboard', methods=['GET'])
@role_required(['admin']) 
@cache.memoize(60)
def admin_dashboard():
    professionals = User.query.filter_by(user_type = 'service professional').all()
    professionals_data = [{
        'id': professional.id,
        'name': professional.name,
        'service_type': professional.service_type,
        'description': professional.description,
        'status': professional.status,
        'feedbacks': [{'feedback_text': feedback.feedback_text} for feedback in professional.feedbacks]
    } for professional in professionals]

    customers = User.query.filter_by(user_type = 'customer').all()
    customers_data = [{
        'id': customer.id,
        'name': customer.name,
        'address': customer.address,
        'status': customer.status
    } for customer in customers]
    return jsonify({'professionals': professionals_data, 'customers': customers_data}), 200

@app.route('/api/approve_professional/<int:user_id>', methods=['PATCH'])
@role_required(['admin'])
def approve_professional(user_id):
    professional = User.query.get_or_404(user_id)
    professional.status = 'Active'
    db.session.commit()
    return jsonify({'message': 'Professional approved successfully'}), 200


@app.route('/api/block_professional/<int:user_id>', methods=['PATCH'])
@role_required(['admin'])
def block_professional(user_id):
    professional = User.query.get_or_404(user_id)
    professional.status = 'Blocked'
    db.session.commit()
    return jsonify({'message': 'Professional blocked successfully'}), 200


@app.route('/api/service', methods=['POST'])
@role_required(['admin'])
def create_service():
    data = request.json
    new_service = Service(
        name=data['name'],
        description=data['description'],
        price=data['price']
    )

    db.session.add(new_service)
    db.session.commit()
    return jsonify({'message': 'Service created successfully'}), 201

@app.route('/api/service/<int:service_id>', methods=['PUT'])
@role_required(['admin'])
def edit_service(service_id):
    service = Service.query.get_or_404(service_id)
    data = request.json

    service.name = data['name']
    service.description = data.get('description')
    service.price = data['price']

    db.session.commit()
    return jsonify({'message': 'Service updated successfully'}), 200

@app.route('/api/service/<int:service_id>', methods=['DELETE'])
@role_required(['admin'])
def delete_service(service_id):
    service = Service.query.get_or_404(service_id)
    db.session.delete(service)
    db.session.commit()
    return jsonify({'message': 'Service deleted successfully'}), 200

@app.route('/api/customer_dashboard', methods=['GET'])
@role_required(['customer'])
@cache.memoize(60)
def customer_dashboard():
    current_user = get_jwt_identity()

    if current_user['user_type'] != 'customer':
        return jsonify({'message': 'Unauthorized'}), 403

    services = Service.query.all()
    service_requests = ServiceRequest.query.filter_by(user_id=current_user['user_id']).all()

    return jsonify({
        'services': [{'id': service.id, 'name': service.name, 'description': service.description, 'price': service.price} for service in services],
        'service_requests': [{'id': request.id, 'status': request.status} for request in service_requests]
    }), 200

@app.route('/api/service_requests', methods=['GET'])
@role_required(['customer'])  
@cache.memoize(60)
def service_requests():
    current_user = get_jwt_identity()
    service_requests = ServiceRequest.query.filter_by(user_id = current_user['user_id']).all()
    service_requests_data = [{
        'id': request.id,
        'service_name': request.service.name,
        'description': request.service.description,
        'price': request.service.price,
        'status': request.status,
        'service_professional_id': request.service_professional_id,
        'service_professional_name': request.service_professional.name,
        'date_of_completion': request.date_of_completion
    } for request in service_requests]
    
    return jsonify(service_requests_data), 200

@app.route('/api/service_requests/<int:id>', methods=['GET'])
@role_required(['customer'])  
@cache.memoize(60)
def service_requests_by_id(id):
    service_request = ServiceRequest.query.get_or_404(id)
    service_request_data = {
        'id': service_request.id,
        'service_name': service_request.service.name,
        'description': service_request.service.description,
        'price': service_request.service.price,
        'status': service_request.status,
        'service_professional_id': service_request.service_professional_id,
        'service_professional_name': service_request.service_professional.name,
        'date_of_completion': service_request.date_of_completion
    }
    return jsonify(service_request_data), 200

@app.route('/api/service_requests/<int:id>', methods=['POST'])
@role_required(['customer']) 
def create_service_request(id):
    service = Service.query.get_or_404(id)
    if not service:
        return jsonify({'message': 'Service not found'}), 404
    
    current_user = get_jwt_identity()
    data = request.json
    new_request = ServiceRequest(service_id = id, user_id = current_user['user_id'], 
                                    service_professional_id = data['service_professional_id'], 
                                    date_of_completion = datetime.strptime(data['completion_date'], '%Y-%m-%d'))

    db.session.add(new_request)
    db.session.commit()
    return jsonify({'message': 'Service request created successfully'}), 201


@app.route('/api/service_requests/<int:id>', methods=['PUT'])
@role_required(['customer'])
def edit_service_request(id):
    service_request = ServiceRequest.query.get_or_404(id)
    
    if not service_request:
        return jsonify({'message': 'Request not found'}), 404

    data = request.json

    service_request.service_professional_id = data['service_professional_id']
    service_request.date_of_completion = datetime.strptime(data['completion_date'], '%Y-%m-%d')
    db.session.commit()
    return jsonify({'message': 'Service request updated successfully'}), 200

@app.route('/api/delete_service_request/<int:id>', methods=['DELETE'])
@role_required(['customer'])
def delete_service_request(id):
    service_request = ServiceRequest.query.get_or_404(id)
    db.session.delete(service_request)
    db.session.commit()
    return jsonify({'message': 'Service request deleted successfully'}), 200

@app.route('/api/submit_feedback/<int:id>', methods=['POST'])
@role_required(['customer'])
def submit_feedback(id):
    if not User.query.get_or_404(id):
        return jsonify({'message': 'Service Professional not found'}), 404
    
    data = request.json
    new_feedback = Feedback(service_professional_id=id, feedback_text=data['feedback_text'])
    db.session.add(new_feedback)
    db.session.commit()
    return jsonify({'message': 'Feedback submitted successfully'}), 201


@app.route('/api/service_professional_dashboard', methods=['GET'])
@role_required(['service professional']) 
@cache.memoize(60)
def service_professional_dashboard():
    current_user = get_jwt_identity()

    pending_requests = ServiceRequest.query.filter_by(service_professional_id=current_user['user_id'], status='Pending').all()
    accepted_requests = ServiceRequest.query.filter_by(service_professional_id=current_user['user_id'], status='Accepted').all()
    completed_requests = ServiceRequest.query.filter_by(service_professional_id=current_user['user_id'], status='Completed').all()

    # print(pending_requests, accepted_requests, completed_requests)    
    return jsonify({
        'pending_requests': [{'id': request.id, 'service_name': request.service.name, 'description': request.service.description,
                                'price': request.service.price, 'status': request.status, 'customer_name': request.user.name, 
                                'customer_address': request.user.address, 'date_of_completion': request.date_of_completion} for request in pending_requests],
        'accepted_requests': [{'id': request.id, 'service_name': request.service.name, 'description': request.service.description,
                                'price': request.service.price, 'status': request.status, 'customer_name': request.user.name, 
                                'customer_address': request.user.address, 'date_of_completion': request.date_of_completion} for request in accepted_requests],
        'completed_requests': [{'id': request.id, 'service_name': request.service.name, 'description': request.service.description,
                                'price': request.service.price, 'status': request.status, 'customer_name': request.user.name, 
                                'customer_address': request.user.address, 'date_of_completion': request.date_of_completion, 'date_of_request': request.date_of_request} for request in completed_requests]
    }), 200

@app.route('/api/accept_service_request/<int:request_id>', methods=['PATCH'])
@role_required(['service professional'])
def accept_service_request(request_id):
    service_request = ServiceRequest.query.get_or_404(request_id)

    if service_request.status in ['Accepted', 'Completed']:
        return jsonify({'message': 'Service request already accepted or completed'}), 400

    service_request.status = 'Accepted'
    db.session.commit()
    return jsonify({'message': 'Service request accepted successfully'}), 200

@app.route('/api/reject_service_request/<int:request_id>', methods=['PATCH'])
@role_required(['service professional'])
def reject_service_request(request_id):
    service_request = ServiceRequest.query.get_or_404(request_id)

    if service_request.status in ['Accepted', 'Completed']:
        return jsonify({'message': 'Service request already accepted or completed'}), 400

    service_request.status = 'Rejected'
    db.session.commit()
    return jsonify({'message': 'Service request rejected successfully'}), 200

@app.route('/api/complete_service_request/<int:request_id>', methods=['PATCH'])
@role_required(['service professional'])
def complete_service_request(request_id):
    service_request = ServiceRequest.query.get_or_404(request_id)

    if service_request.status == 'Accepted':
        service_request.status = 'Completed'
        service_request.date_of_completion = datetime.utcnow()
        db.session.commit()
        return jsonify({'message': 'Service request completed successfully'}), 200

    return jsonify({'message': 'Service request not accepted'}), 400


@app.route('/api/unblock_customer/<int:user_id>', methods=['PATCH'])
@role_required(['admin'])
def unblock_customer(user_id):
    customer = User.query.get_or_404(user_id)
    customer.status = 'Active'
    db.session.commit()
    return jsonify({'message': 'Customer approved successfully'}), 200

@app.route('/api/block_customer/<int:user_id>', methods=['PATCH'])
@role_required(['admin'])
def block_customer(user_id):
    customer = User.query.get_or_404(user_id)
    customer.status = 'Blocked'
    db.session.commit()
    return jsonify({'message': 'Customer blocked successfully'}), 200

@app.before_request
def clear_cache_on_non_get():
    if request.method != 'GET':
        cache.clear()
        
def create_admin_user():
    with app.app_context():
        admin_user = User.query.filter_by(email='admin@gmail.com').first()

        if not admin_user:
            new_admin = User(
                name='Admin',
                email='admin@gmail.com',
                password=generate_password_hash('7894'),
                address='Admin Address',
                user_type='admin',
                service_type=None,
                status='active',
                description='Administrator account'
            )
            db.session.add(new_admin)
            db.session.commit()
            print("Admin user created.")

