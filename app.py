from flask import Flask, render_template, redirect, url_for, flash, request, abort, send_from_directory
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from datetime import datetime, time
import os

# Import configuration and models
from config import Config
from models import db, User, Employee, AttendanceRecord, LeaveRequest, EmployeeDocument, JobPosting, Candidate, PerformanceReview, TrainingProgram, TrainingRecord, SupportTicket, CompanySettings

# --- Initialization ---
app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# --- Helper Functions (Ensuring DB is Ready) ---

def create_initial_data():
    """Creates initial Admin user if none exists."""
    if User.query.filter_by(role='Admin').count() == 0:
        admin_user = User(username='admin', email='admin@hrms.com', role='Admin')
        admin_user.set_password('adminpass')
        db.session.add(admin_user)
        db.session.commit()
        print("Initial Admin User Created: username='admin', password='adminpass'")

with app.app_context():
    db.create_all()
    create_initial_data()


# --- 1. Module 9: User Management & Authentication ---

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and user.check_password(request.form['password']):
            login_user(user, remember=True)
            flash(f'Logged in successfully as {user.role}.', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Login Unsuccessful. Check username and password.', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'success')
    return redirect(url_for('login'))

# --- 2. Core Navigation Routes ---

@app.route('/')
@app.route('/dashboard')
@login_required
def dashboard():
    # Gather all stats for the dashboard
    employee_count = Employee.query.count()
    leave_pending = LeaveRequest.query.filter_by(status='Pending').count()
    
    # Get today's attendance count
    today = datetime.now().date()
    attendance_count = AttendanceRecord.query.filter(
        db.func.date(AttendanceRecord.check_in) == today
    ).count()
    
    # Get active projects count (you may need to adjust this based on your actual model)
    active_projects = 0  # Replace with actual query when you have a Projects model
    
    # Get recent activities (last 5)
    recent_activities = []
    
    # Combine latest leave requests
    recent_leaves = LeaveRequest.query.order_by(LeaveRequest.request_date.desc()).limit(3)
    for leave in recent_leaves:
        recent_activities.append({
            'description': f"{leave.employee.name} requested {leave.leave_type} leave",
            'timestamp': leave.request_date.strftime('%Y-%m-%d %H:%M'),
            'icon': 'calendar'
        })
    
    # Add recent attendance records
    recent_attendance = AttendanceRecord.query.order_by(AttendanceRecord.check_in.desc()).limit(3)
    for record in recent_attendance:
        recent_activities.append({
            'description': f"{record.employee.name} checked in",
            'timestamp': record.check_in.strftime('%Y-%m-%d %H:%M'),
            'icon': 'clock'
        })
    
    # Sort activities by timestamp
    recent_activities = sorted(recent_activities, 
                             key=lambda x: datetime.strptime(x['timestamp'], '%Y-%m-%d %H:%M'),
                             reverse=True)[:5]
    
    return render_template('dashboard.html',
                         employee_count=employee_count,
                         attendance_count=attendance_count,
                         leave_pending=leave_pending,
                         active_projects=active_projects,
                         recent_activities=recent_activities)

# --- 3. Module 1: Employee Management ---

@app.route('/employees')
@login_required
def employee_list():
    # Only HR and Admin can view all records
    if current_user.role not in ['Admin', 'HR']:
        flash('Permission denied.', 'danger')
        return redirect(url_for('dashboard'))
        
    employees = Employee.query.all()
    return render_template('employee.html', employees=employees)

@app.route('/employees/add', methods=['GET', 'POST'])
@login_required
def employee_add():
    if not current_user.role in ['Admin', 'HR']:
        flash('Access denied. Only HR and Admin can add employees.', 'danger')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        # Get form data
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        department = request.form.get('department')
        position = request.form.get('position')
        hire_date = datetime.strptime(request.form.get('hire_date'), '%Y-%m-%d')
        
        # Create new employee
        new_employee = Employee(
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            department=department,
            position=position,
            hire_date=hire_date
        )
        
        try:
            db.session.add(new_employee)
            db.session.commit()
            flash('Employee added successfully!', 'success')
            return redirect(url_for('employee_list'))
        except Exception as e:
            db.session.rollback()
            flash('Error adding employee. Please try again.', 'danger')
            print(f"Error: {str(e)}")
            
    return render_template('employee.html', title='Add Employee')
        
    if request.method == 'POST':
        try:
            # Create the employee first
            new_employee = Employee(
                name=request.form['name'],
                role=request.form['role'],
                department=request.form['department'],
                contact=request.form['contact'],
                date_of_joining=datetime.strptime(request.form['date_of_joining'], '%Y-%m-%d').date()
            )
            db.session.add(new_employee)
            db.session.commit()
            flash(f"Employee {new_employee.name} added successfully!", 'success')
            
            # Create a basic user account for the new employee (optional)
            new_user = User(
                username=new_employee.name.replace(' ', '.').lower(),
                email=f'{new_employee.name.lower().replace(" ", "")}@company.com',
                role='Employee',
                employee_id=new_employee.id
            )
            new_user.set_password('password') # Default password for new employees
            db.session.add(new_user)
            db.session.commit()

            return redirect(url_for('employee_list'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding employee: {e}', 'danger')
            return redirect(url_for('employee_add'))
            
    return render_template('employee_add.html') # Need to create employee_add.html

@app.route('/employees/upload_doc/<int:id>', methods=['POST'])
@login_required
def employee_upload_doc(id):
    if current_user.role not in ['Admin', 'HR']:
        abort(403)
    
    if 'document' not in request.files:
        flash('No file part', 'warning')
        return redirect(url_for('employee_list'))
        
    file = request.files['document']
    doc_type = request.form.get('doc_type')
    
    if file.filename == '':
        flash('No selected file', 'warning')
        return redirect(url_for('employee_list'))
        
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Save file to uploads folder
        file.save(filepath)
        
        # Save record to database
        new_doc = EmployeeDocument(
            employee_id=id,
            filename=filename,
            doc_type=doc_type
        )
        db.session.add(new_doc)
        db.session.commit()
        flash('Document uploaded successfully.', 'success')
    else:
        flash('File type not allowed.', 'danger')
        
    return redirect(url_for('employee_list')) # Redirect back to profile page in full version

# --- 4. Module 2: Attendance Management ---

@app.route('/attendance', methods=['GET', 'POST'])
@login_required
def attendance():
    # Placeholder implementation: Simple check-in/out for the current user
    today = datetime.utcnow().date()
    current_employee = Employee.query.join(User).filter(User.id == current_user.id).first()
    
    if not current_employee:
        flash("Employee profile not linked.", 'danger')
        return redirect(url_for('dashboard'))

    record = AttendanceRecord.query.filter_by(employee_id=current_employee.id, date=today).first()

    if request.method == 'POST':
        action = request.form.get('action') # 'check_in' or 'check_out'
        current_time = datetime.utcnow().time()

        if action == 'check_in':
            if record and record.check_in:
                flash('You have already checked in today.', 'warning')
            else:
                if not record:
                    record = AttendanceRecord(employee_id=current_employee.id, date=today)
                    db.session.add(record)
                record.check_in = current_time
                db.session.commit()
                flash(f'Checked in at {current_time.strftime("%H:%M:%S")}.', 'success')
                
        elif action == 'check_out':
            if not record or not record.check_in:
                flash('Cannot check out. Please check in first.', 'danger')
            elif record.check_out:
                flash('You have already checked out today.', 'warning')
            else:
                record.check_out = current_time
                db.session.commit()
                flash(f'Checked out at {current_time.strftime("%H:%M:%S")}.', 'success')
                
        return redirect(url_for('attendance'))

    return render_template('attendance.html', record=record, today=today, employee=current_employee)

# --- 5. Module 3: Leave Management ---

@app.route('/leave', methods=['GET', 'POST'])
@login_required
def leave_management():
    current_employee = Employee.query.join(User).filter(User.id == current_user.id).first()
    
    if not current_employee:
        flash("Employee profile not linked.", 'danger')
        return redirect(url_for('dashboard'))

    # Employee's own requests
    my_requests = LeaveRequest.query.filter_by(employee_id=current_employee.id).order_by(LeaveRequest.request_date.desc()).all()
    
    # HR/Admin/Manager: View pending requests
    pending_requests = []
    if current_user.role in ['Admin', 'HR', 'Manager']:
        pending_requests = db.session.execute(
            db.select(LeaveRequest, Employee).join(Employee).filter(LeaveRequest.status == 'Pending')
        ).all()
        
    if request.method == 'POST':
        # Handle New Leave Application
        try:
            start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d').date()
            end_date = datetime.strptime(request.form['end_date'], '%Y-%m-%d').date()
            
            new_leave = LeaveRequest(
                employee_id=current_employee.id,
                leave_type=request.form['leave_type'],
                start_date=start_date,
                end_date=end_date,
                reason=request.form['reason']
            )
            db.session.add(new_leave)
            db.session.commit()
            flash('Leave request submitted successfully.', 'success')
            return redirect(url_for('leave_management'))
        except Exception as e:
            flash(f'Error submitting leave: {e}', 'danger')
            return redirect(url_for('leave_management'))

    return render_template('leave.html', 
                           my_requests=my_requests, 
                           pending_requests=pending_requests,
                           is_reviewer=(current_user.role in ['Admin', 'HR', 'Manager']))

@app.route('/leave/action/<int:id>/<action>')
@login_required
def leave_action(id, action):
    if current_user.role not in ['Admin', 'HR', 'Manager']:
        abort(403)
        
    leave_request = LeaveRequest.query.get_or_404(id)
    employee = Employee.query.get(leave_request.employee_id)
    
    if action in ['approve', 'reject']:
        leave_request.status = 'Approved' if action == 'approve' else 'Rejected'
        db.session.commit()
        flash(f'Leave request for {employee.name} has been {leave_request.status}.', 'success')
    
    return redirect(url_for('leave_management'))

# --- 6. Other Modules ---
@app.route('/recruitment')
@login_required
def recruitment():
    # Add logic for JobPosting and Candidate tracking here
    return render_template('recruitment.html')

@app.route('/payroll')
@login_required
def payroll():
    # Add logic for generating payslips here
    return render_template('payroll.html')

@app.route('/performance')
def performance():
    return render_template('performance.html')


@app.route('/helpdesk')
@login_required
def helpdesk():
    # Add logic for support tickets here
    return render_template('helpdesk.html')

@app.route('/reports')
@login_required
def reports():
    # Add logic for generating reports here
    return render_template('reports.html')

@app.route('/settings')
@login_required
def settings():
    # Add logic for company settings here
    return render_template('settings.html')

@app.route('/training')
@login_required
def training():
    # Add logic for training programs here
    return render_template('training.html')


# --- Error Handlers ---
@app.errorhandler(403)
def forbidden(error):
    return render_template('error.html', error_code=403, message='You do not have permission to access this resource.'), 403

# --- Run App ---
if __name__ == '__main__':
    # Ensure uploads directory exists
    if not os.path.exists(Config.UPLOAD_FOLDER):
        os.makedirs(Config.UPLOAD_FOLDER)
    app.run(debug=True)