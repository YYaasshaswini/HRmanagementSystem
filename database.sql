-- This script contains the SQL commands to create all necessary tables 
-- for the HR Management System based on the defined Python models.

-- 1. Employee Management (Module 1)
CREATE TABLE employee (
    id INTEGER NOT NULL, 
    name VARCHAR(100) NOT NULL, 
    role VARCHAR(100) NOT NULL, 
    department VARCHAR(100) DEFAULT 'Unassigned', 
    contact VARCHAR(100), 
    date_of_joining DATE, 
    employment_status VARCHAR(50) DEFAULT 'Active', 
    PRIMARY KEY (id)
);

-- 2. User Management (Module 9)
CREATE TABLE user (
    id INTEGER NOT NULL, 
    username VARCHAR(80) NOT NULL, 
    email VARCHAR(120) NOT NULL, 
    password_hash VARCHAR(128), 
    role VARCHAR(50) DEFAULT 'Employee', 
    employee_id INTEGER, 
    PRIMARY KEY (id), 
    UNIQUE (username), 
    UNIQUE (email), 
    UNIQUE (employee_id), 
    FOREIGN KEY(employee_id) REFERENCES employee (id)
);

-- 3. Employee Documents (Part of Module 1)
CREATE TABLE employee_document (
    id INTEGER NOT NULL, 
    employee_id INTEGER NOT NULL, 
    filename VARCHAR(200) NOT NULL, 
    doc_type VARCHAR(50), 
    upload_date DATETIME, 
    PRIMARY KEY (id), 
    FOREIGN KEY(employee_id) REFERENCES employee (id)
);

-- 4. Attendance Management (Module 2)
CREATE TABLE attendance_record (
    id INTEGER NOT NULL, 
    employee_id INTEGER NOT NULL, 
    date DATE NOT NULL, 
    check_in TIME, 
    check_out TIME, 
    PRIMARY KEY (id), 
    FOREIGN KEY(employee_id) REFERENCES employee (id), 
    UNIQUE (employee_id, date)
);

-- 5. Leave Management (Module 3)
CREATE TABLE leave_request (
    id INTEGER NOT NULL, 
    employee_id INTEGER NOT NULL, 
    leave_type VARCHAR(50) NOT NULL, 
    start_date DATE NOT NULL, 
    end_date DATE NOT NULL, 
    reason TEXT, 
    status VARCHAR(50) DEFAULT 'Pending', 
    request_date DATETIME, 
    PRIMARY KEY (id), 
    FOREIGN KEY(employee_id) REFERENCES employee (id)
);

-- 6. Recruitment - Job Postings (Module 5)
CREATE TABLE job_posting (
    id INTEGER NOT NULL, 
    title VARCHAR(150) NOT NULL, 
    department VARCHAR(100) NOT NULL, 
    description TEXT, 
    status VARCHAR(50) DEFAULT 'Open', 
    PRIMARY KEY (id)
);

-- 7. Recruitment - Candidates (Module 5)
CREATE TABLE candidate (
    id INTEGER NOT NULL, 
    job_id INTEGER NOT NULL, 
    name VARCHAR(100) NOT NULL, 
    email VARCHAR(100), 
    status VARCHAR(50) DEFAULT 'Applied', 
    PRIMARY KEY (id), 
    FOREIGN KEY(job_id) REFERENCES job_posting (id)
);

-- 8. Performance Management (Module 6 Skeleton)
CREATE TABLE performance_review (
    id INTEGER NOT NULL, 
    employee_id INTEGER NOT NULL, 
    review_date DATE, 
    rating FLOAT, 
    comments TEXT, 
    PRIMARY KEY (id), 
    FOREIGN KEY(employee_id) REFERENCES employee (id)
);

-- 9. Helpdesk / Support (Module 12 Skeleton)
CREATE TABLE support_ticket (
    id INTEGER NOT NULL, 
    employee_id INTEGER NOT NULL, 
    subject VARCHAR(200) NOT NULL, 
    category VARCHAR(50), 
    status VARCHAR(50) DEFAULT 'Open', 
    created_at DATETIME, 
    PRIMARY KEY (id), 
    FOREIGN KEY(employee_id) REFERENCES employee (id)
);
CREATE TABLE ticket_response (
    id INTEGER NOT NULL, 
    ticket_id INTEGER NOT NULL, 
    responder_id INTEGER NOT NULL, 
    message TEXT NOT NULL, 
    response_date DATETIME, 
    PRIMARY KEY (id), 
    FOREIGN KEY(ticket_id) REFERENCES support_ticket (id), 
    FOREIGN KEY(responder_id) REFERENCES user (id)
);