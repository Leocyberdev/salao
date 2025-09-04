from flask import Blueprint, request, jsonify, session
from src.models import db, User, Merchant, Employee, Service, EmployeeService, Appointment, Category
from src.routes.auth import merchant_required
from sqlalchemy import func, and_
from datetime import datetime, timedelta, date, time

merchant_bp = Blueprint('merchant', __name__)

def get_merchant_by_user_id(user_id):
    """Obter merchant pelo user_id"""
    return Merchant.query.filter_by(user_id=user_id).first()

@merchant_bp.route('/dashboard', methods=['GET'])
@merchant_required
def dashboard():
    """Dashboard do comerciante"""
    merchant = get_merchant_by_user_id(session['user_id'])
    if not merchant:
        return jsonify({'error': 'Perfil de comerciante não encontrado'}), 404
    
    # Estatísticas básicas
    total_employees = Employee.query.filter_by(merchant_id=merchant.id).count()
    total_services = Service.query.filter_by(merchant_id=merchant.id).count()
    total_appointments = Appointment.query.filter_by(merchant_id=merchant.id).count()
    
    # Agendamentos de hoje
    today = date.today()
    today_appointments = Appointment.query.filter(
        and_(
            Appointment.merchant_id == merchant.id,
            Appointment.appointment_date == today
        )
    ).count()
    
    # Agendamentos por status
    appointments_by_status = db.session.query(
        Appointment.status,
        func.count(Appointment.id)
    ).filter(Appointment.merchant_id == merchant.id).group_by(Appointment.status).all()
    
    # Receita do mês atual
    current_month = datetime.now().replace(day=1)
    monthly_revenue = db.session.query(
        func.sum(Appointment.total_price)
    ).filter(
        and_(
            Appointment.merchant_id == merchant.id,
            Appointment.appointment_date >= current_month.date(),
            Appointment.status.in_(['completed', 'confirmed'])
        )
    ).scalar() or 0
    
    return jsonify({
        'merchant': merchant.to_dict(),
        'stats': {
            'total_employees': total_employees,
            'total_services': total_services,
            'total_appointments': total_appointments,
            'today_appointments': today_appointments,
            'monthly_revenue': float(monthly_revenue)
        },
        'appointments_by_status': dict(appointments_by_status)
    }), 200

# ROTAS DE FUNCIONÁRIOS
@merchant_bp.route('/employees', methods=['GET'])
@merchant_required
def get_employees():
    """Listar funcionários do comerciante"""
    merchant = get_merchant_by_user_id(session['user_id'])
    if not merchant:
        return jsonify({'error': 'Perfil de comerciante não encontrado'}), 404
    
    employees = Employee.query.filter_by(merchant_id=merchant.id).all()
    return jsonify({'employees': [emp.to_dict() for emp in employees]}), 200

@merchant_bp.route('/employees', methods=['POST'])
@merchant_required
def create_employee():
    """Criar novo funcionário"""
    merchant = get_merchant_by_user_id(session['user_id'])
    if not merchant:
        return jsonify({'error': 'Perfil de comerciante não encontrado'}), 404
    
    data = request.get_json()
    
    required_fields = ['name']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} é obrigatório'}), 400
    
    employee = Employee(
        merchant_id=merchant.id,
        name=data['name'],
        email=data.get('email', ''),
        phone=data.get('phone', ''),
        specialties=data.get('specialties', ''),
        working_hours=data.get('working_hours', {})
    )
    
    try:
        db.session.add(employee)
        db.session.commit()
        return jsonify({
            'message': 'Funcionário criado com sucesso',
            'employee': employee.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao criar funcionário'}), 500

@merchant_bp.route('/employees/<int:employee_id>', methods=['PUT'])
@merchant_required
def update_employee(employee_id):
    """Atualizar funcionário"""
    merchant = get_merchant_by_user_id(session['user_id'])
    if not merchant:
        return jsonify({'error': 'Perfil de comerciante não encontrado'}), 404
    
    employee = Employee.query.filter_by(id=employee_id, merchant_id=merchant.id).first()
    if not employee:
        return jsonify({'error': 'Funcionário não encontrado'}), 404
    
    data = request.get_json()
    
    employee.name = data.get('name', employee.name)
    employee.email = data.get('email', employee.email)
    employee.phone = data.get('phone', employee.phone)
    employee.specialties = data.get('specialties', employee.specialties)
    employee.working_hours = data.get('working_hours', employee.working_hours)
    employee.is_active = data.get('is_active', employee.is_active)
    
    try:
        db.session.commit()
        return jsonify({
            'message': 'Funcionário atualizado com sucesso',
            'employee': employee.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao atualizar funcionário'}), 500

@merchant_bp.route('/employees/<int:employee_id>', methods=['DELETE'])
@merchant_required
def delete_employee(employee_id):
    """Excluir funcionário"""
    merchant = get_merchant_by_user_id(session['user_id'])
    if not merchant:
        return jsonify({'error': 'Perfil de comerciante não encontrado'}), 404
    
    employee = Employee.query.filter_by(id=employee_id, merchant_id=merchant.id).first()
    if not employee:
        return jsonify({'error': 'Funcionário não encontrado'}), 404
    
    try:
        db.session.delete(employee)
        db.session.commit()
        return jsonify({'message': 'Funcionário excluído com sucesso'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao excluir funcionário'}), 500

# ROTAS DE SERVIÇOS
@merchant_bp.route('/services', methods=['GET'])
@merchant_required
def get_services():
    """Listar serviços do comerciante"""
    merchant = get_merchant_by_user_id(session['user_id'])
    if not merchant:
        return jsonify({'error': 'Perfil de comerciante não encontrado'}), 404
    
    services = Service.query.filter_by(merchant_id=merchant.id).all()
    return jsonify({'services': [service.to_dict() for service in services]}), 200

@merchant_bp.route('/services', methods=['POST'])
@merchant_required
def create_service():
    """Criar novo serviço"""
    merchant = get_merchant_by_user_id(session['user_id'])
    if not merchant:
        return jsonify({'error': 'Perfil de comerciante não encontrado'}), 404
    
    data = request.get_json()
    
    required_fields = ['name', 'price', 'duration_minutes']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} é obrigatório'}), 400
    
    service = Service(
        merchant_id=merchant.id,
        name=data['name'],
        description=data.get('description', ''),
        price=data['price'],
        duration_minutes=data['duration_minutes'],
        category=data.get('category', '')
    )
    
    try:
        db.session.add(service)
        db.session.commit()
        return jsonify({
            'message': 'Serviço criado com sucesso',
            'service': service.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao criar serviço'}), 500

@merchant_bp.route('/services/<int:service_id>', methods=['PUT'])
@merchant_required
def update_service(service_id):
    """Atualizar serviço"""
    merchant = get_merchant_by_user_id(session['user_id'])
    if not merchant:
        return jsonify({'error': 'Perfil de comerciante não encontrado'}), 404
    
    service = Service.query.filter_by(id=service_id, merchant_id=merchant.id).first()
    if not service:
        return jsonify({'error': 'Serviço não encontrado'}), 404
    
    data = request.get_json()
    
    service.name = data.get('name', service.name)
    service.description = data.get('description', service.description)
    service.price = data.get('price', service.price)
    service.duration_minutes = data.get('duration_minutes', service.duration_minutes)
    service.category = data.get("category", service.category) or None
    service.is_active = data.get('is_active', service.is_active)
    
    try:
        db.session.commit()
        return jsonify({
            'message': 'Serviço atualizado com sucesso',
            'service': service.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao atualizar serviço'}), 500

@merchant_bp.route('/services/<int:service_id>', methods=['DELETE'])
@merchant_required
def delete_service(service_id):
    """Excluir serviço"""
    merchant = get_merchant_by_user_id(session['user_id'])
    if not merchant:
        return jsonify({'error': 'Perfil de comerciante não encontrado'}), 404
    
    service = Service.query.filter_by(id=service_id, merchant_id=merchant.id).first()
    if not service:
        return jsonify({'error': 'Serviço não encontrado'}), 404
    
    try:
        db.session.delete(service)
        db.session.commit()
        return jsonify({'message': 'Serviço excluído com sucesso'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao excluir serviço'}), 500

# ROTAS DE AGENDAMENTOS
@merchant_bp.route('/appointments', methods=['GET'])
@merchant_required
def get_appointments():
    """Listar agendamentos do comerciante"""
    merchant = get_merchant_by_user_id(session['user_id'])
    if not merchant:
        return jsonify({'error': 'Perfil de comerciante não encontrado'}), 404
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    status = request.args.get('status')
    date_filter = request.args.get('date')
    
    query = Appointment.query.filter_by(merchant_id=merchant.id)
    
    if status:
        query = query.filter_by(status=status)
    
    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
            query = query.filter_by(appointment_date=filter_date)
        except ValueError:
            return jsonify({'error': 'Formato de data inválido. Use YYYY-MM-DD'}), 400
    
    appointments = query.order_by(
        Appointment.appointment_date.desc(),
        Appointment.appointment_time.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'appointments': [apt.to_dict() for apt in appointments.items],
        'pagination': {
            'page': appointments.page,
            'pages': appointments.pages,
            'per_page': appointments.per_page,
            'total': appointments.total
        }
    }), 200

@merchant_bp.route('/appointments/<int:appointment_id>/status', methods=['PUT'])
@merchant_required
def update_appointment_status(appointment_id):
    """Atualizar status do agendamento"""
    merchant = get_merchant_by_user_id(session['user_id'])
    if not merchant:
        return jsonify({'error': 'Perfil de comerciante não encontrado'}), 404
    
    appointment = Appointment.query.filter_by(
        id=appointment_id, 
        merchant_id=merchant.id
    ).first()
    if not appointment:
        return jsonify({'error': 'Agendamento não encontrado'}), 404
    
    data = request.get_json()
    new_status = data.get('status')
    
    valid_statuses = ['scheduled', 'confirmed', 'completed', 'cancelled', 'no_show']
    if new_status not in valid_statuses:
        return jsonify({'error': 'Status inválido'}), 400
    
    appointment.status = new_status
    appointment.updated_at = datetime.utcnow()
    
    try:
        db.session.commit()
        return jsonify({
            'message': 'Status do agendamento atualizado com sucesso',
            'appointment': appointment.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao atualizar status do agendamento'}), 500

# ROTAS DE CLIENTES
@merchant_bp.route('/clients', methods=['POST'])
@merchant_required
def create_client():
    """Criar conta de cliente associada ao comerciante"""
    merchant = get_merchant_by_user_id(session['user_id'])
    if not merchant:
        return jsonify({'error': 'Perfil de comerciante não encontrado'}), 404
    
    data = request.get_json()
    
    required_fields = ['username', 'email', 'password']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} é obrigatório'}), 400
    
    # Verificar se username já existe
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username já existe'}), 400
    
    # Verificar se email já existe
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email já existe'}), 400
    
    # Criar usuário cliente associado ao comerciante
    user = User(
        username=data['username'],
        email=data['email'],
        role='client',
        merchant_id=merchant.id  # Associar cliente ao comerciante
    )
    user.set_password(data['password'])
    
    try:
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'message': 'Cliente criado com sucesso',
            'client': user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao criar cliente'}), 500




# ROTAS DE CATEGORIAS
@merchant_bp.route("/categories", methods=["GET"])
@merchant_required
def get_categories():
    """Listar categorias do comerciante"""
    merchant = get_merchant_by_user_id(session["user_id"])
    if not merchant:
        return jsonify({"error": "Perfil de comerciante não encontrado"}), 404

    categories = Category.query.filter_by(merchant_id=merchant.id).all()
    return jsonify({"categories": [cat.to_dict() for cat in categories]}), 200

@merchant_bp.route("/categories", methods=["POST"])
@merchant_required
def create_category():
    """Criar nova categoria"""
    merchant = get_merchant_by_user_id(session["user_id"])
    if not merchant:
        return jsonify({"error": "Perfil de comerciante não encontrado"}), 404

    data = request.get_json()
    name = data.get("name")

    if not name:
        return jsonify({"error": "Nome da categoria é obrigatório"}), 400

    # Verificar se a categoria já existe para este comerciante
    existing_category = Category.query.filter_by(merchant_id=merchant.id, name=name).first()
    if existing_category:
        return jsonify({"error": "Categoria com este nome já existe"}), 409

    category = Category(
        merchant_id=merchant.id,
        name=name
    )

    try:
        db.session.add(category)
        db.session.commit()
        return jsonify({
            "message": "Categoria criada com sucesso",
            "category": category.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Erro ao criar categoria"}), 500

@merchant_bp.route("/categories/<int:category_id>", methods=["PUT"])
@merchant_required
def update_category(category_id):
    """Atualizar categoria"""
    merchant = get_merchant_by_user_id(session["user_id"])
    if not merchant:
        return jsonify({"error": "Perfil de comerciante não encontrado"}), 404

    category = Category.query.filter_by(id=category_id, merchant_id=merchant.id).first()
    if not category:
        return jsonify({"error": "Categoria não encontrada"}), 404

    data = request.get_json()
    new_name = data.get("name")

    if not new_name:
        return jsonify({"error": "Nome da categoria é obrigatório"}), 400

    # Verificar se o novo nome já existe para outra categoria do mesmo comerciante
    existing_category = Category.query.filter(
        Category.merchant_id == merchant.id,
        Category.name == new_name,
        Category.id != category_id
    ).first()
    if existing_category:
        return jsonify({"error": "Já existe uma categoria com este nome"}), 409

    category.name = new_name

    try:
        db.session.commit()
        return jsonify({
            "message": "Categoria atualizada com sucesso",
            "category": category.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Erro ao atualizar categoria"}), 500

@merchant_bp.route("/categories/<int:category_id>", methods=["DELETE"])
@merchant_required
def delete_category(category_id):
    """Excluir categoria"""
    merchant = get_merchant_by_user_id(session["user_id"])
    if not merchant:
        return jsonify({"error": "Perfil de comerciante não encontrado"}), 404

    category = Category.query.filter_by(id=category_id, merchant_id=merchant.id).first()
    if not category:
        return jsonify({"error": "Categoria não encontrada"}), 404

    # Verificar se existem serviços associados a esta categoria
    associated_services = Service.query.filter_by(merchant_id=merchant.id, category=category.name).first()
    if associated_services:
        return jsonify({"error": "Não é possível excluir a categoria. Existem serviços associados a ela."}), 400

    try:
        db.session.delete(category)
        db.session.commit()
        return jsonify({"message": "Categoria excluída com sucesso"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": "Erro ao excluir categoria"}), 500


