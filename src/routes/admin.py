from flask import Blueprint, request, jsonify, session
from src.models import db, User, Merchant, Employee, Service, Appointment
from src.routes.auth import admin_required
from sqlalchemy import func
from datetime import datetime, timedelta

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def dashboard():
    """Dashboard com estatísticas gerais do sistema"""
    
    # Estatísticas básicas
    total_merchants = Merchant.query.count()
    total_users = User.query.count()
    total_appointments = Appointment.query.count()
    pending_merchants = Merchant.query.filter_by(is_approved=False).count()
    
    # Agendamentos por status
    appointments_by_status = db.session.query(
        Appointment.status,
        func.count(Appointment.id)
    ).group_by(Appointment.status).all()
    
    # Novos usuários nos últimos 30 dias
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    new_users_30_days = User.query.filter(User.created_at >= thirty_days_ago).count()
    
    return jsonify({
        'stats': {
            'total_merchants': total_merchants,
            'total_users': total_users,
            'total_appointments': total_appointments,
            'pending_merchants': pending_merchants,
            'new_users_30_days': new_users_30_days
        },
        'appointments_by_status': dict(appointments_by_status)
    }), 200

@admin_bp.route('/merchants', methods=['GET'])
@admin_required
def get_merchants():
    """Listar todos os comerciantes"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    status = request.args.get('status')  # approved, pending, all
    
    query = Merchant.query
    
    if status == 'approved':
        query = query.filter_by(is_approved=True)
    elif status == 'pending':
        query = query.filter_by(is_approved=False)
    
    merchants = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'merchants': [merchant.to_dict() for merchant in merchants.items],
        'pagination': {
            'page': merchants.page,
            'pages': merchants.pages,
            'per_page': merchants.per_page,
            'total': merchants.total
        }
    }), 200

@admin_bp.route('/merchants/<int:merchant_id>', methods=['GET'])
@admin_required
def get_merchant(merchant_id):
    """Obter detalhes de um comerciante específico"""
    merchant = Merchant.query.get_or_404(merchant_id)
    
    # Estatísticas do comerciante
    total_employees = Employee.query.filter_by(merchant_id=merchant_id).count()
    total_services = Service.query.filter_by(merchant_id=merchant_id).count()
    total_appointments = Appointment.query.filter_by(merchant_id=merchant_id).count()
    
    merchant_data = merchant.to_dict()
    merchant_data['stats'] = {
        'total_employees': total_employees,
        'total_services': total_services,
        'total_appointments': total_appointments
    }
    
    return jsonify({'merchant': merchant_data}), 200

@admin_bp.route('/merchants/<int:merchant_id>/approve', methods=['POST'])
@admin_required
def approve_merchant(merchant_id):
    """Aprovar um comerciante"""
    merchant = Merchant.query.get_or_404(merchant_id)
    merchant.is_approved = True
    
    try:
        db.session.commit()
        return jsonify({'message': 'Comerciante aprovado com sucesso'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao aprovar comerciante'}), 500

@admin_bp.route('/merchants/<int:merchant_id>/reject', methods=['POST'])
@admin_required
def reject_merchant(merchant_id):
    """Rejeitar/desaprovar um comerciante"""
    merchant = Merchant.query.get_or_404(merchant_id)
    merchant.is_approved = False
    
    try:
        db.session.commit()
        return jsonify({'message': 'Comerciante rejeitado com sucesso'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao rejeitar comerciante'}), 500

@admin_bp.route('/merchants', methods=['POST'])
@admin_required
def create_merchant():
    """Criar um novo comerciante"""
    data = request.get_json()
    
    required_fields = ['username', 'email', 'password', 'business_name']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} é obrigatório'}), 400
    
    # Verificar se username já existe
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username já existe'}), 400
    
    # Verificar se email já existe
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email já existe'}), 400
    
    try:
        # Criar usuário
        user = User(
            username=data['username'],
            email=data['email'],
            role='merchant'
        )
        user.set_password(data['password'])
        db.session.add(user)
        db.session.flush()  # Para obter o ID do usuário
        
        # Criar perfil de merchant
        merchant = Merchant(
            user_id=user.id,
            business_name=data['business_name'],
            description=data.get('description', ''),
            phone=data.get('phone', ''),
            address=data.get('address', ''),
            city=data.get('city', ''),
            state=data.get('state', ''),
            zip_code=data.get('zip_code', ''),
            is_approved=data.get('is_approved', True)  # Admin pode aprovar diretamente
        )
        db.session.add(merchant)
        db.session.commit()
        
        return jsonify({
            'message': 'Comerciante criado com sucesso',
            'merchant': merchant.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao criar comerciante'}), 500

@admin_bp.route('/merchants/<int:merchant_id>', methods=['PUT'])
@admin_required
def update_merchant(merchant_id):
    """Atualizar dados de um comerciante"""
    merchant = Merchant.query.get_or_404(merchant_id)
    data = request.get_json()
    
    # Atualizar dados do merchant
    merchant.business_name = data.get('business_name', merchant.business_name)
    merchant.description = data.get('description', merchant.description)
    merchant.phone = data.get('phone', merchant.phone)
    merchant.address = data.get('address', merchant.address)
    merchant.city = data.get('city', merchant.city)
    merchant.state = data.get('state', merchant.state)
    merchant.zip_code = data.get('zip_code', merchant.zip_code)
    merchant.is_approved = data.get('is_approved', merchant.is_approved)
    
    # Atualizar dados do usuário se fornecidos
    if 'email' in data:
        merchant.user.email = data['email']
    
    try:
        db.session.commit()
        return jsonify({
            'message': 'Comerciante atualizado com sucesso',
            'merchant': merchant.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao atualizar comerciante'}), 500

@admin_bp.route('/merchants/<int:merchant_id>', methods=['DELETE'])
@admin_required
def delete_merchant(merchant_id):
    """Excluir um comerciante"""
    merchant = Merchant.query.get_or_404(merchant_id)
    
    try:
        # Excluir usuário (cascade irá excluir o merchant)
        db.session.delete(merchant.user)
        db.session.commit()
        return jsonify({'message': 'Comerciante excluído com sucesso'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao excluir comerciante'}), 500

@admin_bp.route('/users', methods=['GET'])
@admin_required
def get_users():
    """Listar todos os usuários"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    role = request.args.get('role')  # admin, merchant, client
    
    query = User.query
    
    if role:
        query = query.filter_by(role=role)
    
    users = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'users': [user.to_dict() for user in users.items],
        'pagination': {
            'page': users.page,
            'pages': users.pages,
            'per_page': users.per_page,
            'total': users.total
        }
    }), 200

@admin_bp.route('/users/<int:user_id>/toggle-status', methods=['POST'])
@admin_required
def toggle_user_status(user_id):
    """Ativar/desativar um usuário"""
    user = User.query.get_or_404(user_id)
    
    # Não permitir desativar o próprio usuário
    if user.id == session['user_id']:
        return jsonify({'error': 'Não é possível desativar sua própria conta'}), 400
    
    user.is_active = not user.is_active
    
    try:
        db.session.commit()
        status = 'ativado' if user.is_active else 'desativado'
        return jsonify({'message': f'Usuário {status} com sucesso'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao alterar status do usuário'}), 500

