from app import app, db
from models import User, Employee, CompanySettings
from datetime import datetime

def init_data():
    with app.app_context():
        # Create admin user if not exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@hrms.com',
                role='Admin'
            )
            admin.set_password('adminpass')
            db.session.add(admin)
            db.session.commit()
            print("Admin user created")
        
        # Create admin's employee profile if not exists
        if not admin.employee:
            admin_employee = Employee(
                first_name='Admin',
                last_name='User',
                email=admin.email,
                phone='1234567890',
                hire_date=datetime.now().date(),
                department='Administration',
                position='System Administrator',
                status='Active'
            )
            db.session.add(admin_employee)
            admin.employee = admin_employee
            db.session.commit()
            print("Admin employee profile created")
            
        # Create company settings if not exists
        if CompanySettings.query.count() == 0:
            settings = CompanySettings(
                company_name="Your Company Name",
                logo_path="",
                address="Company Address",
                contact_email="contact@company.com",
                contact_phone="1234567890",
                working_days="Monday-Friday",
                working_hours="9:00-18:00"
            )
            db.session.add(settings)
            db.session.commit()
            print("Company settings created")
            
        print("Data initialization complete!")

if __name__ == "__main__":
    init_data()