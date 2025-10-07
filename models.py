from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

# --- Module 9: User Management & Roles (Authentication/Authorization) ---

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(50), default='Employee') # Admin, HR, Manager, Employee

    # Link to Employee Profile (One-to-One)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), unique=True, nullable=True)
    employee_profile = db.relationship('Employee', backref='user', uselist=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

# --- Module 1: Employee Management ---

class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100), default='Unassigned')
    contact = db.Column(db.String(100))
    date_of_joining = db.Column(db.Date, default=datetime.utcnow().date())
    employment_status = db.Column(db.String(50), default='Active')

    # Relationships
    leave_requests = db.relationship('LeaveRequest', backref='applicant', lazy=True)
    attendance_records = db.relationship('AttendanceRecord', backref='employee', lazy=True)
    documents = db.relationship('EmployeeDocument', backref='owner', lazy=True)
    
# Employee Document Upload (Part of Module 1)
class EmployeeDocument(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    filename = db.Column(db.String(200), nullable=False)
    doc_type = db.Column(db.String(50)) # Resume, ID Proof, Offer Letter
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)

# --- Module 2: Attendance Management ---

class AttendanceRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow().date())
    check_in = db.Column(db.Time)
    check_out = db.Column(db.Time)
    __table_args__ = (db.UniqueConstraint('employee_id', 'date', name='_employee_date_uc'),)


# --- Module 3: Leave Management ---

class LeaveRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'), nullable=False)
    leave_type = db.Column(db.String(50), nullable=False) 
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    reason = db.Column(db.Text)
    status = db.Column(db.String(50), default='Pending') 
    request_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # A simple balance table would be added here in a full system.

# --- Module 5: Recruitment Management (Skeleton) ---

class JobPosting(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(50), default='Open') 

class Candidate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('job_posting.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(50), default='Applied')