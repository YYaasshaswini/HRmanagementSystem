from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

# --- 1. User Management & Authentication ---
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(50), default='Employee')  # Admin, HR, Manager, Employee
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), unique=True, nullable=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

# --- 2. Employee Management ---
class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    hire_date = db.Column(db.Date, nullable=False)
    department = db.Column(db.String(50))
    position = db.Column(db.String(50))
    status = db.Column(db.String(20), default='Active')  # Active, On Leave, Resigned
    
    @property
    def name(self):
        return f"{self.first_name} {self.last_name}"
    
    # Relationships
    user = db.relationship('User', backref='employee', uselist=False)
    documents = db.relationship('EmployeeDocument', backref='employee', lazy=True)
    attendance_records = db.relationship('AttendanceRecord', backref='employee', lazy=True)
    leave_requests = db.relationship('LeaveRequest', backref='employee', lazy=True)
    performance_reviews = db.relationship('PerformanceReview', backref='employee', lazy=True)
    support_tickets = db.relationship('SupportTicket', backref='employee', lazy=True)

# --- 3. Document Management ---
class EmployeeDocument(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    document_type = db.Column(db.String(50))  # Resume, ID Proof, Offer Letter, etc.
    filename = db.Column(db.String(255))
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)

# --- 4. Attendance Management ---
class AttendanceRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    check_in = db.Column(db.Time)
    check_out = db.Column(db.Time)
    status = db.Column(db.String(20))  # Present, Absent, Half-day
    notes = db.Column(db.String(255))
    __table_args__ = (db.UniqueConstraint('employee_id', 'date', name='_employee_date_uc'),)

# --- 5. Leave Management ---
class LeaveRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    leave_type = db.Column(db.String(50))  # Sick, Casual, Paid, etc.
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    reason = db.Column(db.String(255))
    status = db.Column(db.String(20), default='Pending')  # Pending, Approved, Rejected
    approved_by = db.Column(db.Integer, db.ForeignKey('user.id'))
    request_date = db.Column(db.DateTime, default=datetime.utcnow)

# --- 6. Recruitment Management ---
class JobPosting(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(50))
    description = db.Column(db.Text)
    requirements = db.Column(db.Text)
    status = db.Column(db.String(20), default='Open')  # Open, Closed, On Hold
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
class Candidate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('job_posting.id'))
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(20))
    resume_file = db.Column(db.String(255))
    status = db.Column(db.String(20), default='Applied')  # Applied, Shortlisted, Interviewed, Selected, Rejected
    application_date = db.Column(db.DateTime, default=datetime.utcnow)

# --- 7. Performance Management ---
class PerformanceReview(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    review_period = db.Column(db.String(50))  # e.g., "2025-Q1"
    goals = db.Column(db.Text)
    achievements = db.Column(db.Text)
    rating = db.Column(db.Float)
    reviewer_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    review_date = db.Column(db.DateTime, default=datetime.utcnow)

# --- 8. Training Management ---
class TrainingProgram(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    capacity = db.Column(db.Integer)
    trainer = db.Column(db.String(100))
    status = db.Column(db.String(20), default='Scheduled')  # Scheduled, In Progress, Completed

class TrainingRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    program_id = db.Column(db.Integer, db.ForeignKey('training_program.id'))
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'))
    attendance_status = db.Column(db.String(20))  # Registered, Attended, Completed
    completion_date = db.Column(db.DateTime)
    certification = db.Column(db.String(255))  # Certificate file path

# --- 9. Helpdesk/Support ---
class SupportTicket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    priority = db.Column(db.String(20), default='Medium')  # High, Medium, Low
    status = db.Column(db.String(20), default='Open')  # Open, In Progress, Resolved
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    resolved_at = db.Column(db.DateTime)
    assigned_to = db.Column(db.Integer, db.ForeignKey('user.id'))

# --- 10. Company Settings ---
class CompanySettings(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(100), nullable=False)
    logo_path = db.Column(db.String(255))
    address = db.Column(db.Text)
    contact_email = db.Column(db.String(120))
    contact_phone = db.Column(db.String(20))
    working_days = db.Column(db.String(50))  # e.g., "Monday-Friday"
    working_hours = db.Column(db.String(50))  # e.g., "9:00-18:00"