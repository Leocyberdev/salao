from flask import Blueprint, request, jsonify, session
from src.models import db, User, Merchant, Employee, Service, EmployeeService, Appointment
from src.routes.auth import login_required
from sqlalchemy import and_, or_
from datetime import datetime, date, time, timedelta

client_bp = Blueprint('client', __name__)

def require_client_access():
    """Decorator para verificar se o cliente tem acesso ao comerciante"""
    def decorator(f):
        def decorated_function(*args, **kwargs):
            user = User.query.get(session['user_id'])
            if not user or not user.is_client():
                return jsonify({'error': 'Acesso negado'}), 403
            
            if not user.merchant_id:
                return jsonify({'error': 'Cliente não está associado a nenhum salão'}), 403
            
            return f(*args, **kwargs)
        decorated_function.__name__ = f.__name__
        return decorated_function
    return decorator

@client_bp.route('/my-salon', methods=['GET'])
@login_required
@require_client_access()
def get_my_salon():
    """Obter detalhes do salão ao qual o cliente está associado"""
    user = User.query.get(session['user_id'])
    merchant = Merchant.query.get(user.merchant_id)
    
    if not merchant:
        return jsonify({'error': 'Salão não encontrado'}), 404
    
    # Obter serviços ativos do salão
    services = Service.query.filter_by(merchant_id=merchant.id, is_active=True).all()
    
    # Obter funcionários ativos do salão
    employees = Employee.query.filter_by(merchant_id=merchant.id, is_active=True).all()
    
    merchant_data = merchant.to_dict()
    merchant_data['services'] = [service.to_dict() for service in services]
    merchant_data['employees'] = [employee.to_dict() for employee in employees]
    
    return jsonify({'salon': merchant_data}), 200

@client_bp.route('/services', methods=['GET'])
@login_required
@require_client_access()
def get_services():
    """Listar serviços disponíveis do salão do cliente"""
    user = User.query.get(session['user_id'])
    category = request.args.get('category')
    
    # Buscar apenas serviços do salão ao qual o cliente está associado
    query = Service.query.filter_by(merchant_id=user.merchant_id, is_active=True)
    
    if category:
        query = query.filter_by(category=category)
    
    services = query.all()
    
    # Adicionar informações do comerciante para cada serviço
    services_data = []
    for service in services:
        service_data = service.to_dict()
        service_data['merchant'] = service.merchant.to_dict()
        services_data.append(service_data)
    
    return jsonify({'services': services_data}), 200

@client_bp.route('/merchants/<int:merchant_id>', methods=['GET'])
@login_required
@require_client_access()
def get_merchant_details(merchant_id):
    """Obter detalhes de um merchant específico (apenas o salão do cliente)"""
    user = User.query.get(session['user_id'])
    
    # Verificar se o merchant_id corresponde ao salão do cliente
    if merchant_id != user.merchant_id:
        return jsonify({'error': 'Acesso negado'}), 403
    
    merchant = Merchant.query.get(merchant_id)
    if not merchant:
        return jsonify({'error': 'Salão não encontrado'}), 404
    
    # Obter serviços ativos do salão
    services = Service.query.filter_by(merchant_id=merchant.id, is_active=True).all()
    
    # Obter funcionários ativos do salão
    employees = Employee.query.filter_by(merchant_id=merchant.id, is_active=True).all()
    
    merchant_data = merchant.to_dict()
    merchant_data['services'] = [service.to_dict() for service in services]
    merchant_data['employees'] = [employee.to_dict() for employee in employees]
    
    return jsonify({'merchant': merchant_data}), 200

@client_bp.route('/employees/<int:employee_id>/availability', methods=['GET'])
@login_required
@require_client_access()
def get_employee_availability(employee_id):
    """Verificar disponibilidade de um funcionário do salão do cliente"""
    user = User.query.get(session['user_id'])
    
    # Verificar se o funcionário pertence ao salão do cliente
    employee = Employee.query.filter_by(
        id=employee_id, 
        merchant_id=user.merchant_id, 
        is_active=True
    ).first()
    
    if not employee:
        return jsonify({'error': 'Funcionário não encontrado'}), 404
    
    date_str = request.args.get('date')
    if not date_str:
        return jsonify({'error': 'Data é obrigatória'}), 400
    
    try:
        check_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': 'Formato de data inválido. Use YYYY-MM-DD'}), 400
    
    # Não permitir agendamentos no passado
    if check_date < date.today():
        return jsonify({'error': 'Não é possível agendar para datas passadas'}), 400
    
    # Obter agendamentos existentes para a data
    existing_appointments = Appointment.query.filter(
        and_(
            Appointment.employee_id == employee_id,
            Appointment.appointment_date == check_date,
            Appointment.status.in_(['scheduled', 'confirmed'])
        )
    ).all()
    
    # Gerar horários disponíveis (exemplo: 9h às 18h, intervalos de 30 min)
    available_times = []
    start_hour = 9
    end_hour = 18
    interval_minutes = 30
    
    current_time = datetime.combine(check_date, time(start_hour, 0))
    end_time = datetime.combine(check_date, time(end_hour, 0))
    
    while current_time < end_time:
        time_slot = current_time.time()
        
        # Verificar se o horário está ocupado
        is_occupied = any(
            apt.appointment_time <= time_slot < apt.end_time
            for apt in existing_appointments
        )
        
        if not is_occupied:
            available_times.append(time_slot.strftime('%H:%M'))
        
        current_time += timedelta(minutes=interval_minutes)
    
    return jsonify({
        'employee': employee.to_dict(),
        'date': date_str,
        'available_times': available_times
    }), 200

@client_bp.route('/appointments', methods=['POST'])
@login_required
@require_client_access()
def create_appointment():
    """Criar novo agendamento no salão do cliente"""
    user = User.query.get(session['user_id'])
    data = request.get_json()
    
    required_fields = ['employee_id', 'service_id', 'appointment_date', 'appointment_time']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} é obrigatório'}), 400
    
    # Validar se funcionário e serviço pertencem ao salão do cliente
    employee = Employee.query.filter_by(
        id=data['employee_id'], 
        merchant_id=user.merchant_id,
        is_active=True
    ).first()
    if not employee:
        return jsonify({'error': 'Funcionário não encontrado'}), 404
    
    service = Service.query.filter_by(
        id=data['service_id'],
        merchant_id=user.merchant_id,
        is_active=True
    ).first()
    if not service:
        return jsonify({'error': 'Serviço não encontrado'}), 404
    
    # Validar data e hora
    try:
        appointment_date = datetime.strptime(data['appointment_date'], '%Y-%m-%d').date()
        appointment_time = datetime.strptime(data['appointment_time'], '%H:%M').time()
    except ValueError:
        return jsonify({'error': 'Formato de data ou hora inválido'}), 400
    
    # Não permitir agendamentos no passado
    if appointment_date < date.today():
        return jsonify({'error': 'Não é possível agendar para datas passadas'}), 400
    
    if appointment_date == date.today() and appointment_time <= datetime.now().time():
        return jsonify({'error': 'Não é possível agendar para horários passados'}), 400
    
    # Calcular horário de término
    duration = timedelta(minutes=service.duration_minutes)
    start_datetime = datetime.combine(appointment_date, appointment_time)
    end_datetime = start_datetime + duration
    end_time = end_datetime.time()
    
    # Verificar conflitos de horário
    conflicting_appointment = Appointment.query.filter(
        and_(
            Appointment.employee_id == employee.id,
            Appointment.appointment_date == appointment_date,
            Appointment.status.in_(['scheduled', 'confirmed']),
            or_(
                and_(
                    Appointment.appointment_time <= appointment_time,
                    Appointment.end_time > appointment_time
                ),
                and_(
                    Appointment.appointment_time < end_time,
                    Appointment.end_time >= end_time
                ),
                and_(
                    Appointment.appointment_time >= appointment_time,
                    Appointment.end_time <= end_time
                )
            )
        )
    ).first()
    
    if conflicting_appointment:
        return jsonify({'error': 'Horário não disponível'}), 400
    
    # Criar agendamento
    appointment = Appointment(
        merchant_id=user.merchant_id,  # Usar merchant_id do cliente
        client_id=session['user_id'],
        employee_id=employee.id,
        service_id=service.id,
        appointment_date=appointment_date,
        appointment_time=appointment_time,
        end_time=end_time,
        total_price=service.price,
        notes=data.get('notes', ''),
        status='scheduled'
    )
    
    try:
        db.session.add(appointment)
        db.session.commit()
        
        return jsonify({
            'message': 'Agendamento criado com sucesso',
            'appointment': appointment.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao criar agendamento'}), 500

@client_bp.route('/appointments', methods=['GET'])
@login_required
@require_client_access()
def get_my_appointments():
    """Listar agendamentos do cliente"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    status = request.args.get('status')
    
    query = Appointment.query.filter_by(client_id=session['user_id'])
    
    if status:
        query = query.filter_by(status=status)
    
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

@client_bp.route('/appointments/<int:appointment_id>', methods=['GET'])
@login_required
def get_appointment_details(appointment_id):
    """Obter detalhes de um agendamento específico"""
    appointment = Appointment.query.filter_by(
        id=appointment_id,
        client_id=session['user_id']
    ).first()
    
    if not appointment:
        return jsonify({'error': 'Agendamento não encontrado'}), 404
    
    return jsonify({'appointment': appointment.to_dict()}), 200

@client_bp.route('/appointments/<int:appointment_id>/cancel', methods=['POST'])
@login_required
def cancel_appointment(appointment_id):
    """Cancelar agendamento"""
    appointment = Appointment.query.filter_by(
        id=appointment_id,
        client_id=session['user_id']
    ).first()
    
    if not appointment:
        return jsonify({'error': 'Agendamento não encontrado'}), 404
    
    if appointment.status in ['completed', 'cancelled']:
        return jsonify({'error': 'Agendamento não pode ser cancelado'}), 400
    
    # Verificar se não é muito próximo do horário (ex: pelo menos 2 horas antes)
    appointment_datetime = datetime.combine(appointment.appointment_date, appointment.appointment_time)
    if appointment_datetime - datetime.now() < timedelta(hours=2):
        return jsonify({'error': 'Agendamento só pode ser cancelado com pelo menos 2 horas de antecedência'}), 400
    
    appointment.status = 'cancelled'
    appointment.updated_at = datetime.utcnow()
    
    try:
        db.session.commit()
        return jsonify({
            'message': 'Agendamento cancelado com sucesso',
            'appointment': appointment.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao cancelar agendamento'}), 500

