from flask import Blueprint, render_template, session, redirect, url_for
from src.models import User

web_bp = Blueprint('web', __name__)

@web_bp.route('/')
def index():
    """Página inicial - redireciona baseado no usuário logado"""
    if 'user_id' not in session:
        return redirect('/login')
    
    user = User.query.get(session['user_id'])
    if not user or not user.is_active:
        session.clear()
        return redirect('/login')
    
    # Redirecionar baseado no role
    if user.is_admin():
        return redirect('/admin')
    elif user.is_merchant():
        return redirect('/merchant')
    else:
        return redirect('/client')

@web_bp.route('/login')
def login_page():
    """Página de login"""
    # Se já estiver logado, redirecionar
    if 'user_id' in session:
        return redirect('/')
    
    return render_template('login.html')

@web_bp.route('/admin')
def admin_dashboard():
    """Painel do administrador"""
    if 'user_id' not in session:
        return redirect('/login')
    
    user = User.query.get(session['user_id'])
    if not user or not user.is_admin():
        return redirect('/login')
    
    return render_template('admin_dashboard.html', user=user)

@web_bp.route('/merchant')
def merchant_dashboard():
    """Painel do comerciante"""
    if 'user_id' not in session:
        return redirect('/login')
    
    user = User.query.get(session['user_id'])
    if not user or not user.is_merchant():
        return redirect('/login')
    
    return render_template('merchant_dashboard.html', user=user)

@web_bp.route('/client')
def client_dashboard():
    """Painel do cliente"""
    if 'user_id' not in session:
        return redirect('/login')
    
    user = User.query.get(session['user_id'])
    if not user or not user.is_client():
        return redirect('/login')
    
    return render_template('client_dashboard.html', user=user)


@web_bp.route('/reset-password')
def reset_password_page():
    """Página de redefinição de senha"""
    return render_template('reset_password.html')

