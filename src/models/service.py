from src.models.user import db
from datetime import datetime

class Service(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    merchant_id = db.Column(db.Integer, db.ForeignKey('merchant.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=False)  # Duração em minutos
    category = db.Column(db.String(100))  # Corte, Coloração, Tratamento, etc.
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    employee_services = db.relationship('EmployeeService', backref='service', cascade='all, delete-orphan')
    appointments = db.relationship('Appointment', backref='service')

    def __repr__(self):
        return f'<Service {self.name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'merchant_id': self.merchant_id,
            'name': self.name,
            'description': self.description,
            'price': float(self.price) if self.price else 0,
            'duration_minutes': self.duration_minutes,
            'category': self.category,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class EmployeeService(db.Model):
    """Tabela de relacionamento entre funcionários e serviços que eles podem realizar"""
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    service_id = db.Column(db.Integer, db.ForeignKey('service.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Constraint para evitar duplicatas
    __table_args__ = (db.UniqueConstraint('employee_id', 'service_id', name='unique_employee_service'),)

    def to_dict(self):
        return {
            'id': self.id,
            'employee_id': self.employee_id,
            'service_id': self.service_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

