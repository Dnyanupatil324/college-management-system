"""
Vidyapeeth University — College Management System
Backend: Flask REST API
Author: CMS Team
"""
from flask import render_template
from flask import Flask, request, jsonify, session
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from flask_jwt_extended import (
    JWTManager, create_access_token, jwt_required, get_jwt_identity
)
from functools import wraps
import mysql.connector
import os
from datetime import timedelta, datetime
import re

# ─────────────────────────────────────────────
# App Configuration
# ─────────────────────────────────────────────
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'vidyapeeth-cms-secret-2025')
app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-vidyapeeth')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=8)

CORS(app, resources={r"/api/*": {"origins": "*"}})
bcrypt = Bcrypt(app)
jwt = JWTManager(app)

# ─────────────────────────────────────────────
# Database Connection
# ─────────────────────────────────────────────
DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'localhost'),
    'user': os.environ.get('DB_USER', 'root'),
    'password': os.environ.get('DB_PASS', 'password'),
    'database': os.environ.get('DB_NAME', 'vidyapeeth_cms'),
    'autocommit': False,
    'charset': 'utf8mb4',
}

def get_db():
    """Get a fresh database connection."""
    return mysql.connector.connect(**DB_CONFIG)

def query_db(sql, params=None, fetchone=False, commit=False):
    """Execute a query and return results."""
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(sql, params or ())
        if commit:
            conn.commit()
            return cursor.lastrowid
        result = cursor.fetchone() if fetchone else cursor.fetchall()
        return result
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()

# ─────────────────────────────────────────────
# Decorators
# ─────────────────────────────────────────────
def role_required(*roles):
    """Decorator to restrict endpoint access by role."""
    def decorator(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            identity = get_jwt_identity()
            if identity['role'] not in roles:
                return jsonify({'error': 'Access denied'}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator

def log_activity(user_id, role, action):
    """Insert an activity log entry."""
    try:
        query_db(
            "INSERT INTO activity_logs (user_id, role, action, ip_address, created_at) VALUES (%s,%s,%s,%s,%s)",
            (user_id, role, action, request.remote_addr, datetime.now()),
            commit=True
        )
    except Exception:
        pass  # Logging should never break the main flow

# ─────────────────────────────────────────────
# ── AUTH ROUTES ──────────────────────────────
# ─────────────────────────────────────────────

@app.route('/api/auth/login', methods=['POST'])
def login():
    """Authenticate any user (student / teacher / admin)."""
    data = request.get_json()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    role = data.get('role', 'student')          # expected: student | teacher | admin

    table_map = {'student': 'students', 'teacher': 'teachers', 'admin': 'admins'}
    table = table_map.get(role)
    if not table:
        return jsonify({'error': 'Invalid role'}), 400

    user = query_db(f"SELECT * FROM {table} WHERE email=%s", (email,), fetchone=True)
    if not user or not bcrypt.check_password_hash(user['password_hash'], password):
        return jsonify({'error': 'Invalid credentials'}), 401

    token = create_access_token(identity={'id': user['id'], 'role': role, 'name': user['full_name']})
    log_activity(user['id'], role, 'Login')

    return jsonify({
        'token': token,
        'user': {
            'id': user['id'],
            'name': user['full_name'],
            'email': user['email'],
            'role': role,
        }
    }), 200


@app.route('/api/auth/forgot-password', methods=['POST'])
def forgot_password():
    """Send OTP to registered email (stub — integrate real mailer)."""
    data = request.get_json()
    email = data.get('email', '').strip().lower()
    # TODO: Send OTP via SMTP / SendGrid
    return jsonify({'message': 'If the email is registered, an OTP has been sent.'}), 200


@app.route('/api/auth/reset-password', methods=['POST'])
def reset_password():
    """Reset password using OTP."""
    data = request.get_json()
    email = data.get('email')
    otp = data.get('otp')
    new_password = data.get('new_password')
    # TODO: Verify OTP from cache/DB, then update password
    hashed = bcrypt.generate_password_hash(new_password).decode('utf-8')
    # query_db("UPDATE students SET password_hash=%s WHERE email=%s", (hashed, email), commit=True)
    return jsonify({'message': 'Password reset successful'}), 200

# ─────────────────────────────────────────────
# ── STUDENT ROUTES ───────────────────────────
# ─────────────────────────────────────────────

@app.route('/api/students', methods=['GET'])
@role_required('admin', 'teacher')
def get_students():
    dept = request.args.get('dept')
    sem = request.args.get('semester')
    search = request.args.get('search', '')
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 20))
    offset = (page - 1) * per_page

    sql = "SELECT id, roll_no, full_name, email, department, semester, phone FROM students WHERE 1=1"
    params = []
    if dept:
        sql += " AND department=%s"; params.append(dept)
    if sem:
        sql += " AND semester=%s"; params.append(sem)
    if search:
        sql += " AND (full_name LIKE %s OR roll_no LIKE %s OR email LIKE %s)"
        like = f"%{search}%"
        params += [like, like, like]
    sql += f" LIMIT {per_page} OFFSET {offset}"

    students = query_db(sql, params)
    total = query_db("SELECT COUNT(*) AS cnt FROM students", fetchone=True)['cnt']
    return jsonify({'students': students, 'total': total, 'page': page}), 200


@app.route('/api/students/<int:student_id>', methods=['GET'])
@jwt_required()
def get_student(student_id):
    student = query_db("SELECT * FROM students WHERE id=%s", (student_id,), fetchone=True)
    if not student:
        return jsonify({'error': 'Student not found'}), 404
    student.pop('password_hash', None)
    return jsonify(student), 200


@app.route('/api/students', methods=['POST'])
@role_required('admin')
def create_student():
    data = request.get_json()
    required = ['roll_no', 'full_name', 'email', 'password', 'department', 'semester']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400

    hashed = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    try:
        new_id = query_db(
            """INSERT INTO students (roll_no,full_name,email,password_hash,department,semester,
               phone,address,dob,blood_group,guardian_name,guardian_phone,created_at)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            (data['roll_no'], data['full_name'], data['email'], hashed, data['department'],
             data['semester'], data.get('phone'), data.get('address'), data.get('dob'),
             data.get('blood_group'), data.get('guardian_name'), data.get('guardian_phone'),
             datetime.now()),
            commit=True
        )
        log_activity(get_jwt_identity()['id'], 'admin', f"Created student: {data['roll_no']}")
        return jsonify({'message': 'Student created', 'id': new_id}), 201
    except mysql.connector.IntegrityError:
        return jsonify({'error': 'Roll number or email already exists'}), 409


@app.route('/api/students/<int:student_id>', methods=['PUT'])
@role_required('admin')
def update_student(student_id):
    data = request.get_json()
    query_db(
        "UPDATE students SET full_name=%s,email=%s,department=%s,semester=%s,phone=%s WHERE id=%s",
        (data['full_name'], data['email'], data['department'], data['semester'], data.get('phone'), student_id),
        commit=True
    )
    return jsonify({'message': 'Updated successfully'}), 200


@app.route('/api/students/<int:student_id>', methods=['DELETE'])
@role_required('admin')
def delete_student(student_id):
    query_db("DELETE FROM students WHERE id=%s", (student_id,), commit=True)
    return jsonify({'message': 'Deleted'}), 200

# ─────────────────────────────────────────────
# ── TEACHER ROUTES ───────────────────────────
# ─────────────────────────────────────────────

@app.route('/api/teachers', methods=['GET'])
@role_required('admin')
def get_teachers():
    teachers = query_db("SELECT id,full_name,email,department,designation,phone FROM teachers")
    return jsonify(teachers), 200


@app.route('/api/teachers', methods=['POST'])
@role_required('admin')
def create_teacher():
    data = request.get_json()
    hashed = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    new_id = query_db(
        """INSERT INTO teachers (full_name,email,password_hash,department,designation,phone,qualification,created_at)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
        (data['full_name'], data['email'], hashed, data['department'], data.get('designation'),
         data.get('phone'), data.get('qualification'), datetime.now()),
        commit=True
    )
    return jsonify({'message': 'Teacher created', 'id': new_id}), 201

# ─────────────────────────────────────────────
# ── ATTENDANCE ROUTES ─────────────────────────
# ─────────────────────────────────────────────

@app.route('/api/attendance', methods=['GET'])
@jwt_required()
def get_attendance():
    identity = get_jwt_identity()
    student_id = request.args.get('student_id', identity['id'] if identity['role'] == 'student' else None)
    subject_id = request.args.get('subject_id')
    month = request.args.get('month')

    sql = "SELECT a.*, s.subject_name FROM attendance a JOIN subjects s ON a.subject_id=s.id WHERE a.student_id=%s"
    params = [student_id]
    if subject_id:
        sql += " AND a.subject_id=%s"; params.append(subject_id)
    if month:
        sql += " AND MONTH(a.date)=%s"; params.append(month)

    records = query_db(sql, params)
    # Summary
    total = len(records)
    present = sum(1 for r in records if r['status'] == 'present')
    pct = round((present / total * 100), 1) if total else 0
    return jsonify({'records': records, 'summary': {'total': total, 'present': present, 'percentage': pct}}), 200


@app.route('/api/attendance', methods=['POST'])
@role_required('teacher', 'admin')
def mark_attendance():
    """Mark attendance for an entire class in one call."""
    data = request.get_json()
    subject_id = data['subject_id']
    date = data['date']           # YYYY-MM-DD
    records = data['records']     # [{student_id, status}]

    conn = get_db()
    cursor = conn.cursor()
    try:
        for rec in records:
            cursor.execute(
                """INSERT INTO attendance (student_id, subject_id, date, status)
                   VALUES (%s,%s,%s,%s)
                   ON DUPLICATE KEY UPDATE status=%s""",
                (rec['student_id'], subject_id, date, rec['status'], rec['status'])
            )
        conn.commit()
        log_activity(get_jwt_identity()['id'], get_jwt_identity()['role'],
                     f"Marked attendance for subject {subject_id} on {date}")
        return jsonify({'message': 'Attendance saved', 'count': len(records)}), 200
    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        cursor.close()
        conn.close()

# ─────────────────────────────────────────────
# ── MARKS ROUTES ─────────────────────────────
# ─────────────────────────────────────────────

@app.route('/api/marks', methods=['GET'])
@jwt_required()
def get_marks():
    identity = get_jwt_identity()
    student_id = request.args.get('student_id', identity['id'] if identity['role'] == 'student' else None)
    semester = request.args.get('semester')

    sql = """SELECT m.*,s.subject_name,s.subject_code,s.max_internal,s.max_external
             FROM marks m JOIN subjects s ON m.subject_id=s.id WHERE m.student_id=%s"""
    params = [student_id]
    if semester:
        sql += " AND s.semester=%s"; params.append(semester)

    records = query_db(sql, params)
    # Calculate CGPA
    total_marks = sum((r['internal_marks'] or 0) + (r['external_marks'] or 0) for r in records)
    max_marks = sum((r['max_internal'] or 0) + (r['max_external'] or 0) for r in records)
    percentage = round(total_marks / max_marks * 100, 2) if max_marks else 0

    return jsonify({'marks': records, 'percentage': percentage}), 200


@app.route('/api/marks', methods=['POST'])
@role_required('teacher', 'admin')
def save_marks():
    data = request.get_json()
    records = data['records']  # [{student_id, subject_id, internal, external, exam_type}]
    conn = get_db()
    cursor = conn.cursor()
    try:
        for rec in records:
            cursor.execute(
                """INSERT INTO marks (student_id,subject_id,internal_marks,external_marks,exam_type,entered_by,updated_at)
                   VALUES (%s,%s,%s,%s,%s,%s,%s)
                   ON DUPLICATE KEY UPDATE internal_marks=%s,external_marks=%s,updated_at=%s""",
                (rec['student_id'], rec['subject_id'], rec['internal'], rec['external'],
                 rec.get('exam_type','midterm'), get_jwt_identity()['id'], datetime.now(),
                 rec['internal'], rec['external'], datetime.now())
            )
        conn.commit()
        return jsonify({'message': 'Marks saved'}), 200
    finally:
        cursor.close()
        conn.close()

# ─────────────────────────────────────────────
# ── ASSIGNMENTS ROUTES ────────────────────────
# ─────────────────────────────────────────────

@app.route('/api/assignments', methods=['GET'])
@jwt_required()
def get_assignments():
    identity = get_jwt_identity()
    subject_id = request.args.get('subject_id')
    sql = "SELECT a.*, t.full_name AS teacher_name, s.subject_name FROM assignments a JOIN teachers t ON a.teacher_id=t.id JOIN subjects s ON a.subject_id=s.id WHERE 1=1"
    params = []
    if identity['role'] == 'teacher':
        sql += " AND a.teacher_id=%s"; params.append(identity['id'])
    if subject_id:
        sql += " AND a.subject_id=%s"; params.append(subject_id)
    return jsonify(query_db(sql, params)), 200


@app.route('/api/assignments', methods=['POST'])
@role_required('teacher', 'admin')
def create_assignment():
    data = request.get_json()
    new_id = query_db(
        """INSERT INTO assignments (title,description,subject_id,teacher_id,due_date,max_marks,created_at)
           VALUES (%s,%s,%s,%s,%s,%s,%s)""",
        (data['title'], data['description'], data['subject_id'], get_jwt_identity()['id'],
         data['due_date'], data.get('max_marks', 20), datetime.now()),
        commit=True
    )
    return jsonify({'message': 'Assignment created', 'id': new_id}), 201


@app.route('/api/assignments/<int:assignment_id>/submit', methods=['POST'])
@role_required('student')
def submit_assignment(assignment_id):
    student_id = get_jwt_identity()['id']
    file_url = request.json.get('file_url', '')   # handle file upload separately
    query_db(
        "INSERT INTO assignment_submissions (assignment_id,student_id,submitted_at,file_url) VALUES (%s,%s,%s,%s) ON DUPLICATE KEY UPDATE submitted_at=%s,file_url=%s",
        (assignment_id, student_id, datetime.now(), file_url, datetime.now(), file_url),
        commit=True
    )
    return jsonify({'message': 'Submitted successfully'}), 200

# ─────────────────────────────────────────────
# ── FEES ROUTES ──────────────────────────────
# ─────────────────────────────────────────────

@app.route('/api/fees', methods=['GET'])
@jwt_required()
def get_fees():
    identity = get_jwt_identity()
    student_id = request.args.get('student_id', identity['id'] if identity['role'] == 'student' else None)
    records = query_db("SELECT * FROM fees WHERE student_id=%s ORDER BY due_date DESC", (student_id,))
    total_paid = sum(r['amount'] for r in records if r['status'] == 'paid')
    total_due = sum(r['amount'] for r in records if r['status'] == 'pending')
    return jsonify({'fees': records, 'total_paid': total_paid, 'total_due': total_due}), 200


@app.route('/api/fees/pay', methods=['POST'])
@jwt_required()
def pay_fee():
    data = request.get_json()
    fee_id = data['fee_id']
    query_db(
        "UPDATE fees SET status='paid', paid_date=%s, payment_mode=%s WHERE id=%s",
        (datetime.now(), data.get('mode', 'online'), fee_id),
        commit=True
    )
    return jsonify({'message': 'Payment recorded'}), 200

# ─────────────────────────────────────────────
# ── NOTICES ROUTES ───────────────────────────
# ─────────────────────────────────────────────

@app.route('/api/notices', methods=['GET'])
def get_notices():
    category = request.args.get('category')
    sql = "SELECT n.*, a.full_name AS author FROM notices n JOIN admins a ON n.created_by=a.id WHERE n.is_active=1"
    params = []
    if category:
        sql += " AND n.category=%s"; params.append(category)
    sql += " ORDER BY n.created_at DESC LIMIT 20"
    return jsonify(query_db(sql, params)), 200


@app.route('/api/notices', methods=['POST'])
@role_required('admin')
def create_notice():
    data = request.get_json()
    new_id = query_db(
        "INSERT INTO notices (title,body,category,is_active,created_by,created_at) VALUES (%s,%s,%s,1,%s,%s)",
        (data['title'], data['body'], data.get('category','general'), get_jwt_identity()['id'], datetime.now()),
        commit=True
    )
    return jsonify({'message': 'Notice published', 'id': new_id}), 201


@app.route('/api/notices/<int:notice_id>', methods=['DELETE'])
@role_required('admin')
def delete_notice(notice_id):
    query_db("UPDATE notices SET is_active=0 WHERE id=%s", (notice_id,), commit=True)
    return jsonify({'message': 'Removed'}), 200

# ─────────────────────────────────────────────
# ── SUBJECTS / COURSES ────────────────────────
# ─────────────────────────────────────────────

@app.route('/api/subjects', methods=['GET'])
@jwt_required()
def get_subjects():
    dept = request.args.get('department')
    sem = request.args.get('semester')
    sql = "SELECT * FROM subjects WHERE 1=1"
    params = []
    if dept:
        sql += " AND department=%s"; params.append(dept)
    if sem:
        sql += " AND semester=%s"; params.append(sem)
    return jsonify(query_db(sql, params)), 200

# ─────────────────────────────────────────────
# ── ANALYTICS ROUTES ─────────────────────────
# ─────────────────────────────────────────────

@app.route('/api/analytics/overview', methods=['GET'])
@role_required('admin', 'teacher')
def analytics_overview():
    students_count = query_db("SELECT COUNT(*) AS cnt FROM students", fetchone=True)['cnt']
    teachers_count = query_db("SELECT COUNT(*) AS cnt FROM teachers", fetchone=True)['cnt']
    fees_collected = query_db("SELECT SUM(amount) AS total FROM fees WHERE status='paid'", fetchone=True)['total'] or 0
    fees_pending  = query_db("SELECT SUM(amount) AS total FROM fees WHERE status='pending'", fetchone=True)['total'] or 0

    # Avg attendance
    att = query_db(
        "SELECT AVG(CASE WHEN status='present' THEN 100 ELSE 0 END) AS avg_att FROM attendance",
        fetchone=True
    )
    avg_attendance = round(att['avg_att'] or 0, 1)

    dept_distribution = query_db(
        "SELECT department, COUNT(*) AS count FROM students GROUP BY department"
    )

    return jsonify({
        'students': students_count,
        'teachers': teachers_count,
        'fees_collected': float(fees_collected),
        'fees_pending': float(fees_pending),
        'avg_attendance': avg_attendance,
        'dept_distribution': dept_distribution,
    }), 200


@app.route('/api/analytics/student/<int:student_id>', methods=['GET'])
@jwt_required()
def student_analytics(student_id):
    """Per-student performance summary."""
    marks = query_db(
        "SELECT s.subject_name, m.internal_marks, m.external_marks FROM marks m JOIN subjects s ON m.subject_id=s.id WHERE m.student_id=%s",
        (student_id,)
    )
    att = query_db(
        "SELECT COUNT(*) AS total, SUM(CASE WHEN status='present' THEN 1 ELSE 0 END) AS present FROM attendance WHERE student_id=%s",
        (student_id,), fetchone=True
    )
    att_pct = round(att['present'] / att['total'] * 100, 1) if att and att['total'] else 0
    return jsonify({'marks': marks, 'attendance_percentage': att_pct}), 200

# ─────────────────────────────────────────────
# ── ACTIVITY LOGS ─────────────────────────────
# ─────────────────────────────────────────────

@app.route('/api/logs', methods=['GET'])
@role_required('admin')
def get_logs():
    page = int(request.args.get('page', 1))
    per_page = 50
    offset = (page - 1) * per_page
    logs = query_db(f"SELECT * FROM activity_logs ORDER BY created_at DESC LIMIT {per_page} OFFSET {offset}")
    return jsonify(logs), 200

# ─────────────────────────────────────────────
# ── DEPARTMENTS ──────────────────────────────
# ─────────────────────────────────────────────

@app.route('/api/departments', methods=['GET'])
def get_departments():
    depts = query_db("SELECT * FROM departments ORDER BY name")
    return jsonify(depts), 200


@app.route('/api/departments', methods=['POST'])
@role_required('admin')
def create_department():
    data = request.get_json()
    new_id = query_db(
        "INSERT INTO departments (name,code,hod_id,founded_year,description) VALUES (%s,%s,%s,%s,%s)",
        (data['name'], data['code'], data.get('hod_id'), data.get('founded_year'), data.get('description')),
        commit=True
    )
    return jsonify({'message': 'Department created', 'id': new_id}), 201

# ─────────────────────────────────────────────
# FRONTEND ROUTES
# ─────────────────────────────────────────────

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/login')
def login_page():
    return render_template('auth/login.html')

@app.route('/student/dashboard')
def student_dashboard():
    return render_template('student/dashboard.html')

@app.route('/teacher/dashboard')
def teacher_dashboard():
    return render_template('teacher/dashboard.html')

@app.route('/admin/dashboard')
def admin_dashboard():
    return render_template('admin/dashboard.html')
# ─────────────────────────────────────────────
# ── HEALTH CHECK ─────────────────────────────
# ─────────────────────────────────────────────

@app.route('/api/health', methods=['GET'])
def health():
    try:
        conn = get_db()
        conn.close()
        db_status = 'connected'
    except Exception:
        db_status = 'disconnected'
    return jsonify({'status': 'ok', 'db': db_status, 'time': str(datetime.now())}), 200

# ─────────────────────────────────────────────
# Error handlers
# ─────────────────────────────────────────────
@app.errorhandler(404)
def not_found(_):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Internal server error', 'detail': str(e)}), 500

# ─────────────────────────────────────────────
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
