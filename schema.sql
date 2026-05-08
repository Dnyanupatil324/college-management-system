-- ============================================================
-- Vidyapeeth University — College Management System
-- MySQL Database Schema
-- Run: mysql -u root -p < database.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS vidyapeeth_cms
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE vidyapeeth_cms;

-- ─────────────────────────────────────────────
-- DEPARTMENTS
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS departments (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100) NOT NULL,
    code          VARCHAR(10)  NOT NULL UNIQUE,
    hod_id        INT          DEFAULT NULL,
    founded_year  YEAR,
    description   TEXT,
    is_active     TINYINT(1)   DEFAULT 1,
    created_at    DATETIME     DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_code (code)
);

-- ─────────────────────────────────────────────
-- ADMINS
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS admins (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    full_name     VARCHAR(100) NOT NULL,
    email         VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    phone         VARCHAR(15),
    designation   VARCHAR(100) DEFAULT 'Administrator',
    is_active     TINYINT(1)   DEFAULT 1,
    last_login    DATETIME,
    created_at    DATETIME     DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_email (email)
);

-- ─────────────────────────────────────────────
-- TEACHERS
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS teachers (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    full_name       VARCHAR(100) NOT NULL,
    email           VARCHAR(150) NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    department      VARCHAR(10)  NOT NULL,
    designation     VARCHAR(100) DEFAULT 'Assistant Professor',
    qualification   VARCHAR(200),
    phone           VARCHAR(15),
    address         TEXT,
    dob             DATE,
    profile_photo   VARCHAR(255),
    joining_date    DATE,
    is_active       TINYINT(1)   DEFAULT 1,
    last_login      DATETIME,
    created_at      DATETIME     DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department) REFERENCES departments(code) ON DELETE RESTRICT,
    INDEX idx_dept   (department),
    INDEX idx_email  (email)
);

-- ─────────────────────────────────────────────
-- STUDENTS
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS students (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    roll_no          VARCHAR(20)  NOT NULL UNIQUE,
    full_name        VARCHAR(100) NOT NULL,
    email            VARCHAR(150) NOT NULL UNIQUE,
    password_hash    VARCHAR(255) NOT NULL,
    department       VARCHAR(10)  NOT NULL,
    semester         TINYINT      NOT NULL DEFAULT 1,
    batch_year       YEAR,
    phone            VARCHAR(15),
    address          TEXT,
    dob              DATE,
    blood_group      VARCHAR(5),
    gender           ENUM('M','F','Other'),
    profile_photo    VARCHAR(255),
    guardian_name    VARCHAR(100),
    guardian_phone   VARCHAR(15),
    is_active        TINYINT(1)   DEFAULT 1,
    last_login       DATETIME,
    created_at       DATETIME     DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department) REFERENCES departments(code) ON DELETE RESTRICT,
    INDEX idx_roll   (roll_no),
    INDEX idx_dept   (department),
    INDEX idx_sem    (semester),
    INDEX idx_email  (email)
);

-- ─────────────────────────────────────────────
-- SUBJECTS / COURSES
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS subjects (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    subject_code    VARCHAR(20)  NOT NULL UNIQUE,
    subject_name    VARCHAR(150) NOT NULL,
    department      VARCHAR(10)  NOT NULL,
    semester        TINYINT      NOT NULL,
    credits         TINYINT      DEFAULT 3,
    max_internal    TINYINT      DEFAULT 40,
    max_external    TINYINT      DEFAULT 60,
    is_lab          TINYINT(1)   DEFAULT 0,
    teacher_id      INT,
    created_at      DATETIME     DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (department) REFERENCES departments(code) ON DELETE RESTRICT,
    FOREIGN KEY (teacher_id) REFERENCES teachers(id) ON DELETE SET NULL,
    INDEX idx_dept_sem (department, semester)
);

-- ─────────────────────────────────────────────
-- ATTENDANCE
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS attendance (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    student_id    INT          NOT NULL,
    subject_id    INT          NOT NULL,
    date          DATE         NOT NULL,
    status        ENUM('present','absent','late','holiday') NOT NULL DEFAULT 'absent',
    remarks       VARCHAR(255),
    marked_by     INT,                  -- teacher_id
    created_at    DATETIME     DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id)  REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id)  REFERENCES subjects(id) ON DELETE CASCADE,
    FOREIGN KEY (marked_by)   REFERENCES teachers(id) ON DELETE SET NULL,
    UNIQUE KEY uk_att (student_id, subject_id, date),
    INDEX idx_student_sub (student_id, subject_id),
    INDEX idx_date        (date)
);

-- ─────────────────────────────────────────────
-- MARKS
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS marks (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    student_id      INT          NOT NULL,
    subject_id      INT          NOT NULL,
    internal_marks  DECIMAL(5,2) DEFAULT 0,
    external_marks  DECIMAL(5,2) DEFAULT 0,
    exam_type       ENUM('unit_test','midterm','end_semester','practical') DEFAULT 'midterm',
    entered_by      INT,
    updated_at      DATETIME     DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id)  REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY (subject_id)  REFERENCES subjects(id) ON DELETE CASCADE,
    FOREIGN KEY (entered_by)  REFERENCES teachers(id) ON DELETE SET NULL,
    UNIQUE KEY uk_marks (student_id, subject_id, exam_type),
    INDEX idx_student (student_id),
    INDEX idx_subject (subject_id)
);

-- ─────────────────────────────────────────────
-- ASSIGNMENTS
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS assignments (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    title         VARCHAR(200) NOT NULL,
    description   TEXT,
    subject_id    INT          NOT NULL,
    teacher_id    INT          NOT NULL,
    due_date      DATETIME     NOT NULL,
    max_marks     TINYINT      DEFAULT 20,
    is_active     TINYINT(1)   DEFAULT 1,
    created_at    DATETIME     DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (subject_id)  REFERENCES subjects(id) ON DELETE CASCADE,
    FOREIGN KEY (teacher_id)  REFERENCES teachers(id) ON DELETE CASCADE,
    INDEX idx_subject (subject_id),
    INDEX idx_due     (due_date)
);

-- ─────────────────────────────────────────────
-- ASSIGNMENT SUBMISSIONS
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS assignment_submissions (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    assignment_id   INT          NOT NULL,
    student_id      INT          NOT NULL,
    submitted_at    DATETIME     DEFAULT CURRENT_TIMESTAMP,
    file_url        VARCHAR(500),
    marks_obtained  DECIMAL(5,2),
    feedback        TEXT,
    is_late         TINYINT(1)   GENERATED ALWAYS AS (
                      submitted_at > (SELECT due_date FROM assignments WHERE id = assignment_id)
                    ) STORED,
    FOREIGN KEY (assignment_id) REFERENCES assignments(id) ON DELETE CASCADE,
    FOREIGN KEY (student_id)    REFERENCES students(id)    ON DELETE CASCADE,
    UNIQUE KEY uk_submission (assignment_id, student_id),
    INDEX idx_student (student_id)
);

-- ─────────────────────────────────────────────
-- FEES
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS fees (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    student_id      INT              NOT NULL,
    fee_type        VARCHAR(100)     NOT NULL,   -- tuition, lab, exam, etc.
    amount          DECIMAL(10,2)    NOT NULL,
    academic_year   VARCHAR(10)      NOT NULL,   -- 2024-25
    semester        TINYINT,
    due_date        DATE             NOT NULL,
    paid_date       DATE,
    payment_mode    ENUM('online','upi','dd','cash','cheque') DEFAULT 'online',
    transaction_id  VARCHAR(100),
    status          ENUM('pending','paid','waived','partial') DEFAULT 'pending',
    remarks         VARCHAR(255),
    created_at      DATETIME         DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    INDEX idx_student (student_id),
    INDEX idx_status  (status),
    INDEX idx_year    (academic_year)
);

-- ─────────────────────────────────────────────
-- NOTICES
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS notices (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    title         VARCHAR(255) NOT NULL,
    body          TEXT         NOT NULL,
    category      ENUM('academic','exam','fee','event','general','urgent') DEFAULT 'general',
    target_role   ENUM('all','student','teacher','admin') DEFAULT 'all',
    is_active     TINYINT(1)   DEFAULT 1,
    created_by    INT          NOT NULL,
    expires_at    DATE,
    created_at    DATETIME     DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by) REFERENCES admins(id) ON DELETE CASCADE,
    INDEX idx_category   (category),
    INDEX idx_created_at (created_at)
);

-- ─────────────────────────────────────────────
-- EVENTS
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS events (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    title         VARCHAR(255) NOT NULL,
    description   TEXT,
    event_date    DATETIME     NOT NULL,
    venue         VARCHAR(200),
    organizer     VARCHAR(100),
    is_active     TINYINT(1)   DEFAULT 1,
    created_by    INT,
    created_at    DATETIME     DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by) REFERENCES admins(id) ON DELETE SET NULL,
    INDEX idx_date (event_date)
);

-- ─────────────────────────────────────────────
-- TIMETABLE
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS timetable (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    department    VARCHAR(10)  NOT NULL,
    semester      TINYINT      NOT NULL,
    section       CHAR(1)      DEFAULT 'A',
    subject_id    INT,
    teacher_id    INT,
    day_of_week   ENUM('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday') NOT NULL,
    start_time    TIME         NOT NULL,
    end_time      TIME         NOT NULL,
    room          VARCHAR(20),
    FOREIGN KEY (subject_id)  REFERENCES subjects(id)  ON DELETE SET NULL,
    FOREIGN KEY (teacher_id)  REFERENCES teachers(id)  ON DELETE SET NULL,
    INDEX idx_dept_sem (department, semester)
);

-- ─────────────────────────────────────────────
-- STUDY MATERIALS / NOTES
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS study_materials (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    title         VARCHAR(255) NOT NULL,
    description   TEXT,
    subject_id    INT          NOT NULL,
    teacher_id    INT          NOT NULL,
    unit_number   TINYINT,
    file_url      VARCHAR(500) NOT NULL,
    file_type     VARCHAR(10),
    file_size     INT,           -- bytes
    download_count INT          DEFAULT 0,
    is_active     TINYINT(1)   DEFAULT 1,
    created_at    DATETIME     DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (subject_id)  REFERENCES subjects(id)  ON DELETE CASCADE,
    FOREIGN KEY (teacher_id)  REFERENCES teachers(id)  ON DELETE CASCADE,
    INDEX idx_subject (subject_id)
);

-- ─────────────────────────────────────────────
-- RESEARCH
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS research (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    title         VARCHAR(300) NOT NULL,
    abstract      TEXT,
    authors       TEXT,
    journal       VARCHAR(300),
    publish_year  YEAR,
    doi           VARCHAR(200),
    department    VARCHAR(10),
    category      ENUM('paper','project','publication','patent') DEFAULT 'paper',
    file_url      VARCHAR(500),
    created_at    DATETIME     DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_dept (department),
    INDEX idx_year (publish_year)
);

-- ─────────────────────────────────────────────
-- ACTIVITY LOGS
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS activity_logs (
    id            BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id       INT,
    role          ENUM('student','teacher','admin','system') DEFAULT 'system',
    action        TEXT         NOT NULL,
    ip_address    VARCHAR(45),
    user_agent    VARCHAR(500),
    status        ENUM('success','failed','warning') DEFAULT 'success',
    created_at    DATETIME     DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user    (user_id),
    INDEX idx_role    (role),
    INDEX idx_created (created_at)
);

-- ─────────────────────────────────────────────
-- OTP / PASSWORD RESET
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS password_reset_otps (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    email         VARCHAR(150) NOT NULL,
    otp           VARCHAR(10)  NOT NULL,
    expires_at    DATETIME     NOT NULL,
    used          TINYINT(1)   DEFAULT 0,
    created_at    DATETIME     DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_email (email)
);

-- ─────────────────────────────────────────────
-- HOSTEL
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS hostel_rooms (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    room_no       VARCHAR(20)  NOT NULL UNIQUE,
    hostel_block  VARCHAR(10),
    capacity      TINYINT      DEFAULT 2,
    occupied      TINYINT      DEFAULT 0,
    room_type     ENUM('single','double','triple') DEFAULT 'double',
    fee_per_sem   DECIMAL(10,2)
);

CREATE TABLE IF NOT EXISTS hostel_allotments (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    student_id    INT          NOT NULL UNIQUE,
    room_id       INT          NOT NULL,
    allotted_from DATE,
    allotted_till DATE,
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY (room_id)    REFERENCES hostel_rooms(id) ON DELETE CASCADE
);

-- ─────────────────────────────────────────────
-- ALTER: add HOD FK after teachers table exists
-- ─────────────────────────────────────────────
ALTER TABLE departments
  ADD CONSTRAINT fk_dept_hod FOREIGN KEY (hod_id) REFERENCES teachers(id) ON DELETE SET NULL;

-- ─────────────────────────────────────────────
-- SEED DATA
-- ─────────────────────────────────────────────

-- Departments
INSERT IGNORE INTO departments (name, code, founded_year) VALUES
('Computer Science & Engineering', 'CSE', 1985),
('Electronics & Communication',    'ECE', 1990),
('Mechanical Engineering',          'ME',  1975),
('Civil Engineering',               'CE',  1972),
('Electrical Engineering',          'EEE', 1980),
('Management Studies',              'MBA', 1995);

-- Default admin (password: Admin@123)
INSERT IGNORE INTO admins (full_name, email, password_hash, designation) VALUES
('Prof. R.K. Verma', 'admin@vidyapeeth.edu',
 '$2b$12$LxVKM4/kMcRHp0ESkXLhiO.3N2r15s5Mm1FrPGWe3Nb3cBm7hVfEe',
 'Registrar');

-- Demo teacher (password: Teacher@123)
INSERT IGNORE INTO teachers (full_name, email, password_hash, department, designation, qualification) VALUES
('Dr. Priya Mehta', 'priya.mehta@vidyapeeth.edu',
 '$2b$12$LxVKM4/kMcRHp0ESkXLhiO.3N2r15s5Mm1FrPGWe3Nb3cBm7hVfEe',
 'CSE', 'Associate Professor', 'Ph.D Computer Science');

-- Demo student (password: Student@123)
INSERT IGNORE INTO students (roll_no, full_name, email, password_hash, department, semester, batch_year, blood_group) VALUES
('21CSE0042', 'Aryan Sharma', 'aryan.sharma@vidyapeeth.edu',
 '$2b$12$LxVKM4/kMcRHp0ESkXLhiO.3N2r15s5Mm1FrPGWe3Nb3cBm7hVfEe',
 'CSE', 5, 2021, 'B+');

-- Subjects
INSERT IGNORE INTO subjects (subject_code, subject_name, department, semester, credits, max_internal, max_external) VALUES
('CS501', 'Data Structures',         'CSE', 5, 4, 40, 60),
('CS502', 'Computer Networks',       'CSE', 5, 3, 40, 60),
('CS503', 'Database Management',     'CSE', 5, 4, 40, 60),
('CS504', 'Operating Systems',       'CSE', 5, 3, 40, 60),
('CS505', 'Software Engineering',    'CSE', 5, 3, 40, 60);

-- Sample marks for demo student (id=1)
INSERT IGNORE INTO marks (student_id, subject_id, internal_marks, external_marks, exam_type, entered_by) VALUES
(1, 1, 36, 54, 'end_semester', 1),
(1, 2, 32, 48, 'end_semester', 1),
(1, 3, 38, 56, 'end_semester', 1),
(1, 4, 30, 45, 'end_semester', 1),
(1, 5, 35, 52, 'end_semester', 1);

-- Sample fees
INSERT IGNORE INTO fees (student_id, fee_type, amount, academic_year, semester, due_date, paid_date, payment_mode, status) VALUES
(1, 'Tuition Fee',  60000, '2024-25', 5, '2024-07-31', '2024-07-15', 'online', 'paid'),
(1, 'Lab Fee',       8500, '2024-25', 5, '2024-07-31', '2024-07-15', 'upi',    'paid'),
(1, 'Exam Fee',      4000, '2024-25', 5, '2024-11-30', '2024-11-28', 'online', 'paid');

-- Sample notice
INSERT IGNORE INTO notices (title, body, category, created_by) VALUES
('Semester 5 Exam Registration Open',
 'All Semester 5 students must register for end-semester examinations before December 15, 2025. Fee: ₹500.',
 'exam', 1);

-- ─────────────────────────────────────────────
-- VIEWS for common queries
-- ─────────────────────────────────────────────

CREATE OR REPLACE VIEW v_student_attendance_summary AS
SELECT
    a.student_id,
    s.full_name,
    s.roll_no,
    sub.subject_name,
    COUNT(*)                                              AS total_classes,
    SUM(a.status = 'present')                             AS present_count,
    ROUND(SUM(a.status = 'present') / COUNT(*) * 100, 1) AS attendance_pct
FROM attendance a
JOIN students s  ON a.student_id = s.id
JOIN subjects sub ON a.subject_id = sub.id
GROUP BY a.student_id, a.subject_id;

CREATE OR REPLACE VIEW v_student_result_summary AS
SELECT
    m.student_id,
    s.roll_no,
    s.full_name,
    sub.subject_name,
    sub.subject_code,
    m.internal_marks,
    m.external_marks,
    (m.internal_marks + m.external_marks) AS total_marks,
    CASE
        WHEN (m.internal_marks + m.external_marks) >= 90 THEN 'O'
        WHEN (m.internal_marks + m.external_marks) >= 80 THEN 'A+'
        WHEN (m.internal_marks + m.external_marks) >= 70 THEN 'A'
        WHEN (m.internal_marks + m.external_marks) >= 60 THEN 'B+'
        WHEN (m.internal_marks + m.external_marks) >= 50 THEN 'B'
        ELSE 'F'
    END AS grade,
    CASE WHEN (m.internal_marks + m.external_marks) >= 40 THEN 'Pass' ELSE 'Fail' END AS result
FROM marks m
JOIN students s  ON m.student_id = s.id
JOIN subjects sub ON m.subject_id = sub.id;
