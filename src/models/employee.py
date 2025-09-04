from src.models.user import db
from datetime import datetime

class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    merchant_id = db.Column(db.Integer, db.ForeignKey('merchant.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(120))
    phone = db.Column(db.String(20))
    specialties = db.Column(db.Text)  # Especialidades do funcionário
    working_hours = db.Column(db.JSON)  # {"monday": {"start": "09:00", "end": "17:00"}, ...}
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    appointments = db.relationship('Appointment', backref='employee')
    employee_services = db.relationship('EmployeeService', backref='employee', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Employee {self.name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'merchant_id': self.merchant_id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'specialties': self.specialties,
            'working_hours': self.working_hours,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

