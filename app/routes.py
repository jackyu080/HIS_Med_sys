from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from .extensions import db
from .models import Patient, Visit, Location, AcupunctureSession, Medicine, MedicineTransaction

bp = Blueprint('main', __name__)


def generate_chart_no():
    last = Patient.query.order_by(Patient.id.desc()).first()
    next_id = 1 if not last else last.id + 1
    return f'P{datetime.now().strftime("%Y%m")}{next_id:04d}'


@bp.route('/')
def index():
    patients_count = Patient.query.count()
    visits_today = Visit.query.filter(db.func.date(Visit.created_at) == datetime.utcnow().date()).count()
    active_needles = AcupunctureSession.query.filter(AcupunctureSession.status != '已拔針').count()
    low_medicines = Medicine.query.filter(Medicine.stock_qty <= Medicine.alert_qty).all()
    recent_visits = Visit.query.order_by(Visit.created_at.desc()).limit(8).all()
    return render_template('index.html', patients_count=patients_count, visits_today=visits_today,
                           active_needles=active_needles, low_medicines=low_medicines, recent_visits=recent_visits)


@bp.route('/patients')
def patients():
    q = request.args.get('q', '').strip()
    query = Patient.query
    if q:
        query = query.filter(db.or_(Patient.name.contains(q), Patient.chart_no.contains(q), Patient.phone.contains(q)))
    rows = query.order_by(Patient.id.desc()).all()
    return render_template('patients.html', rows=rows, q=q)


@bp.route('/patients/new', methods=['GET', 'POST'])
def patient_new():
    if request.method == 'POST':
        patient = Patient(
            chart_no=generate_chart_no(),
            name=request.form['name'],
            gender=request.form.get('gender'),
            birth_date=request.form.get('birth_date'),
            phone=request.form.get('phone'),
            allergies=request.form.get('allergies'),
            chronic_history=request.form.get('chronic_history'),
            note=request.form.get('note'),
        )
        db.session.add(patient)
        db.session.commit()
        flash('病患資料已建立')
        return redirect(url_for('main.patient_detail', patient_id=patient.id))
    return render_template('patient_form.html')


@bp.route('/patients/<int:patient_id>')
def patient_detail(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    locations = Location.query.filter_by(is_active=True).all()
    return render_template('patient_detail.html', patient=patient, locations=locations)


@bp.route('/visits/new/<int:patient_id>', methods=['POST'])
def visit_new(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    visit = Visit(
        patient_id=patient.id,
        location_id=int(request.form['location_id']),
        visit_type=request.form['visit_type'],
        chief_complaint=request.form.get('chief_complaint'),
        diagnosis=request.form.get('diagnosis'),
        treatment=request.form.get('treatment'),
        recorder=request.form.get('recorder'),
    )
    db.session.add(visit)
    db.session.commit()
    flash('看診紀錄已新增')
    return redirect(url_for('main.visit_detail', visit_id=visit.id))


@bp.route('/visits/<int:visit_id>')
def visit_detail(visit_id):
    visit = Visit.query.get_or_404(visit_id)
    return render_template('visit_detail.html', visit=visit)


@bp.route('/acupuncture')
def acupuncture_board():
    rows = AcupunctureSession.query.filter(AcupunctureSession.status != '已拔針').order_by(AcupunctureSession.start_time.asc()).all()
    return render_template('acupuncture_board.html', rows=rows)


@bp.route('/acupuncture/new/<int:visit_id>', methods=['POST'])
def acupuncture_new(visit_id):
    session = AcupunctureSession(
        visit_id=visit_id,
        points=request.form['points'],
        operator=request.form.get('operator'),
        retain_minutes=int(request.form.get('retain_minutes') or 15),
        note=request.form.get('note'),
    )
    db.session.add(session)
    db.session.commit()
    flash('針灸紀錄已建立')
    return redirect(url_for('main.visit_detail', visit_id=visit_id))


@bp.route('/acupuncture/remove/<int:session_id>', methods=['POST'])
def acupuncture_remove(session_id):
    session = AcupunctureSession.query.get_or_404(session_id)
    session.status = '已拔針'
    session.removed_at = datetime.utcnow()
    db.session.commit()
    flash('已標記為拔針完成')
    return redirect(url_for('main.acupuncture_board'))


@bp.route('/medicines', methods=['GET', 'POST'])
def medicines():
    locations = Location.query.all()
    if request.method == 'POST':
        medicine = Medicine.query.get_or_404(int(request.form['medicine_id']))
        qty = int(request.form['quantity'])
        txn_type = request.form['txn_type']
        if txn_type in ['out', 'dispatch', 'usage']:
            medicine.stock_qty = max(0, medicine.stock_qty - qty)
        else:
            medicine.stock_qty += qty
        txn = MedicineTransaction(
            medicine_id=medicine.id,
            location_id=int(request.form['location_id']) if request.form.get('location_id') else None,
            txn_type=txn_type,
            quantity=qty,
            note=request.form.get('note'),
        )
        db.session.add(txn)
        db.session.commit()
        flash('藥品異動已記錄')
        return redirect(url_for('main.medicines'))
    rows = Medicine.query.order_by(Medicine.name.asc()).all()
    txns = MedicineTransaction.query.order_by(MedicineTransaction.created_at.desc()).limit(15).all()
    return render_template('medicines.html', rows=rows, txns=txns, locations=locations)


@bp.route('/locations')
def locations():
    rows = Location.query.order_by(Location.id.asc()).all()
    return render_template('locations.html', rows=rows)
