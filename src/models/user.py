from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import secrets

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='client')  # admin, merchant, client
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    reset_token = db.Column(db.String(100), unique=True, nullable=True)
    reset_token_expires = db.Column(db.DateTime, nullable=True)
    
    # Campo para associar cliente ao comerciante
    merchant_id = db.Column(db.Integer, nullable=True)
    
    # Relacionamentos
    merchant_profile = db.relationship('Merchant', backref='user', uselist=False, cascade='all, delete-orphan', foreign_keys='Merchant.user_id')
    appointments_as_client = db.relationship('Appointment', foreign_keys='Appointment.client_id', backref='client')

    def __repr__(self):
        return f'<User {self.username}>'

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def generate_reset_token(self):
        self.reset_token = secrets.token_urlsafe(32)
        return self.reset_token
    
    def is_admin(self):
        return self.role == 'admin'
    
    def is_merchant(self):
        return self.role == 'merchant'
    
    def is_client(self):
        return self.role == 'client'

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'merchant_id': self.merchant_id
        }

