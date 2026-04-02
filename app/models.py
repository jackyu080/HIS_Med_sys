from datetime import datetime, timedelta
from .extensions import db


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False, unique=True)
    role = db.Column(db.String(50), nullable=False)


class Location(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    address = db.Column(db.String(200))
    is_active = db.Column(db.Boolean, default=True)


class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    chart_no = db.Column(db.String(30), nullable=False, unique=True)
    name = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.String(10))
    birth_date = db.Column(db.String(20))
    phone = db.Column(db.String(30))
    allergies = db.Column(db.Text)
    chronic_history = db.Column(db.Text)
    note = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Visit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    location_id = db.Column(db.Integer, db.ForeignKey('location.id'), nullable=False)
    visit_type = db.Column(db.String(20), nullable=False)
    chief_complaint = db.Column(db.Text)
    diagnosis = db.Column(db.Text)
    treatment = db.Column(db.Text)
    recorder = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    patient = db.relationship('Patient', backref='visits')
    location = db.relationship('Location', backref='visits')


class AcupunctureSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    visit_id = db.Column(db.Integer, db.ForeignKey('visit.id'), nullable=False)
    points = db.Column(db.Text, nullable=False)
    operator = db.Column(db.String(50))
    start_time = db.Column(db.DateTime, default=datetime.utcnow)
    retain_minutes = db.Column(db.Integer, default=15)
    removed_at = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='已下針')
    note = db.Column(db.Text)

    visit = db.relationship('Visit', backref='acupuncture_sessions')

    @property
    def due_time(self):
        return self.start_time + timedelta(minutes=self.retain_minutes)

    @property
    def remaining_seconds(self):
        target = self.due_time
        delta = target - datetime.utcnow()
        return int(delta.total_seconds())


class Medicine(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    unit = db.Column(db.String(20), default='包')
    stock_qty = db.Column(db.Integer, default=0)
    alert_qty = db.Column(db.Integer, default=10)
    note = db.Column(db.Text)


class MedicineTransaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    medicine_id = db.Column(db.Integer, db.ForeignKey('medicine.id'), nullable=False)
    location_id = db.Column(db.Integer, db.ForeignKey('location.id'))
    txn_type = db.Column(db.String(30), nullable=False)  # in, out, dispatch, usage
    quantity = db.Column(db.Integer, nullable=False)
    note = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    medicine = db.relationship('Medicine', backref='transactions')
    location = db.relationship('Location', backref='medicine_transactions')
