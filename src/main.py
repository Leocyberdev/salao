import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory
from flask_cors import CORS
from src.models import db, User, Merchant, Employee, Service, EmployeeService, Appointment
from src.routes.user import user_bp
from src.routes.auth import auth_bp
from src.routes.admin import admin_bp
from src.routes.merchant import merchant_bp
from src.routes.client import client_bp
from src.routes.web import web_bp

app = Flask(__name__, 
            static_folder=os.path.join(os.path.dirname(__file__), 'static'),
            template_folder=os.path.join(os.path.dirname(__file__), 'templates'))
app.config['SECRET_KEY'] = 'asdf#FGSgvasgf$5$WGT'

# Habilitar CORS para todas as rotas
CORS(app)

app.register_blueprint(web_bp)
app.register_blueprint(user_bp, url_prefix='/api')
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(admin_bp, url_prefix='/api/admin')
app.register_blueprint(merchant_bp, url_prefix='/api/merchant')
app.register_blueprint(client_bp, url_prefix='/api/client')

# Configuração do banco de dados
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

def create_admin_user():
    """Cria o usuário administrador padrão se não existir"""
    admin = User.query.filter_by(username='gael').first()
    if not admin:
        admin = User(
            username='gael',
            email='admin@salon.com',
            role='admin'
        )
        admin.set_password('123456')
        db.session.add(admin)
        db.session.commit()
        print("Usuário administrador criado: gael / 123456")

with app.app_context():
    db.create_all()
    create_admin_user()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

