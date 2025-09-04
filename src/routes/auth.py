from flask import Blueprint, request, jsonify, session
from src.models import db, User, Merchant
from functools import wraps
from datetime import datetime, timedelta
import secrets

auth_bp = Blueprint('auth', __name__)

def login_required(f):
    """Decorator para rotas que requerem autenticação"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Autenticação necessária'}), 401
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """Decorator para rotas que requerem privilégios de administrador"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Autenticação necessária'}), 401
        
        user = User.query.get(session['user_id'])
        if not user or not user.is_admin():
            return jsonify({'error': 'Acesso negado. Privilégios de administrador necessários'}), 403
        return f(*args, **kwargs)
    return decorated_function

def merchant_required(f):
    """Decorator para rotas que requerem privilégios de comerciante"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Autenticação necessária'}), 401
        
        user = User.query.get(session['user_id'])
        if not user or not (user.is_merchant() or user.is_admin()):
            return jsonify({'error': 'Acesso negado. Privilégios de comerciante necessários'}), 403
        return f(*args, **kwargs)
    return decorated_function

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Username e password são obrigatórios'}), 400
    
    user = User.query.filter_by(username=data['username']).first()
    
    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Credenciais inválidas'}), 401
    
    if not user.is_active:
        return jsonify({'error': 'Conta desativada'}), 401
    
    # Criar sessão
    session['user_id'] = user.id
    session['user_role'] = user.role
    session['username'] = user.username
    
    # Retornar dados do usuário e URL de redirecionamento
    redirect_url = '/'
    if user.is_admin():
        redirect_url = '/admin'
    elif user.is_merchant():
        redirect_url = '/merchant'
    else:
        redirect_url = '/client'
    
    return jsonify({
        'message': 'Login realizado com sucesso',
        'user': user.to_dict(),
        'redirect_url': redirect_url
    }), 200

@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    session.clear()
    return jsonify({'message': 'Logout realizado com sucesso'}), 200

@auth_bp.route('/register', methods=['POST'])
def register():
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
    
    # Criar usuário
    user = User(
        username=data['username'],
        email=data['email'],
        role=data.get('role', 'client')  # Default é client
    )
    user.set_password(data['password'])
    
    try:
        db.session.add(user)
        db.session.commit()
        
        # Se for comerciante, criar perfil de merchant
        if user.role == 'merchant':
            merchant = Merchant(
                user_id=user.id,
                business_name=data.get('business_name', ''),
                description=data.get('description', ''),
                phone=data.get('phone', ''),
                address=data.get('address', ''),
                city=data.get('city', ''),
                state=data.get('state', ''),
                zip_code=data.get('zip_code', '')
            )
            db.session.add(merchant)
            db.session.commit()
        
        return jsonify({
            'message': 'Usuário criado com sucesso',
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao criar usuário'}), 500

@auth_bp.route('/me', methods=['GET'])
@login_required
def get_current_user():
    user = User.query.get(session['user_id'])
    if not user:
        return jsonify({'error': 'Usuário não encontrado'}), 404
    
    return jsonify({'user': user.to_dict()}), 200

@auth_bp.route('/check-session', methods=['GET'])
def check_session():
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user and user.is_active:
            return jsonify({
                'authenticated': True,
                'user': user.to_dict()
            }), 200
    
    return jsonify({'authenticated': False}), 200



@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """Solicitar recuperação de senha"""
    data = request.get_json()
    
    if not data or not data.get('email'):
        return jsonify({'error': 'Email é obrigatório'}), 400
    
    user = User.query.filter_by(email=data['email']).first()
    
    if not user:
        # Por segurança, sempre retornar sucesso mesmo se o email não existir
        return jsonify({'message': 'Se o email existir em nossa base, você receberá um link de recuperação'}), 200
    
    # Gerar token de recuperação
    token = user.generate_reset_token()
    user.reset_token_expires = datetime.utcnow() + timedelta(hours=1)  # Token válido por 1 hora
    
    try:
        db.session.commit()
        
        # Aqui você implementaria o envio de email
        # Por enquanto, vamos simular o envio
        print(f"Token de recuperação para {user.email}: {token}")
        print(f"Link de recuperação: http://localhost:5000/reset-password?token={token}")
        
        return jsonify({
            'message': 'Link de recuperação enviado para seu email',
            'token': token  # Em produção, remover esta linha
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao processar solicitação'}), 500

@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """Redefinir senha usando token"""
    data = request.get_json()
    
    required_fields = ['token', 'new_password']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field} é obrigatório'}), 400
    
    user = User.query.filter_by(reset_token=data['token']).first()
    
    if not user:
        return jsonify({'error': 'Token inválido'}), 400
    
    # Verificar se o token não expirou
    if user.reset_token_expires and user.reset_token_expires < datetime.utcnow():
        return jsonify({'error': 'Token expirado'}), 400
    
    # Redefinir senha
    user.set_password(data['new_password'])
    user.reset_token = None
    user.reset_token_expires = None
    
    try:
        db.session.commit()
        return jsonify({'message': 'Senha redefinida com sucesso'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Erro ao redefinir senha'}), 500

@auth_bp.route('/validate-reset-token', methods=['POST'])
def validate_reset_token():
    """Validar token de recuperação"""
    data = request.get_json()
    
    if not data or not data.get('token'):
        return jsonify({'error': 'Token é obrigatório'}), 400
    
    user = User.query.filter_by(reset_token=data['token']).first()
    
    if not user:
        return jsonify({'valid': False, 'error': 'Token inválido'}), 200
    
    # Verificar se o token não expirou
    if user.reset_token_expires and user.reset_token_expires < datetime.utcnow():
        return jsonify({'valid': False, 'error': 'Token expirado'}), 200
    
    return jsonify({
        'valid': True,
        'user': {
            'email': user.email,
            'username': user.username
        }
    }), 200

