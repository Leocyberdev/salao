from src.models.user import db
from datetime import datetime

class Merchant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    business_name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    phone = db.Column(db.String(20))
    address = db.Column(db.String(500))
    city = db.Column(db.String(100))
    state = db.Column(db.String(50))
    zip_code = db.Column(db.String(20))
    opening_hours = db.Column(db.JSON)  # {"monday": {"open": "09:00", "close": "18:00"}, ...}
    is_approved = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    employees = db.relationship('Employee', backref='merchant', cascade='all, delete-orphan')
    services = db.relationship('Service', backref='merchant', cascade='all, delete-orphan')
    appointments = db.relationship('Appointment', backref='merchant')

    def __repr__(self):
        return f'<Merchant {self.business_name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'business_name': self.business_name,
            'description': self.description,
            'phone': self.phone,
            'address': self.address,
            'city': self.city,
            'state': self.state,
            'zip_code': self.zip_code,
            'opening_hours': self.opening_hours,
            'is_approved': self.is_approved,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'user': self.user.to_dict() if self.user else None
        }

