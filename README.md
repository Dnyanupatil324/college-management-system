# 🎓 Vidyapeeth University — College Management System

A **full-stack, production-ready College Management System** with role-based dashboards for Students, Teachers, and Administrators.

---

## 🚀 Features

| Module | Details |
|---|---|
| **Roles** | Student · Teacher · Admin — separate dashboards & permissions |
| **Auth** | JWT Authentication · Password Hashing (bcrypt) · Forgot Password / OTP |
| **Student** | Attendance · Results · Notes Download · Assignment Upload · Timetable · Fee Status · ID Card Generator · Online Exam Portal |
| **Teacher** | Mark Attendance · Add Marks · Upload Notes · Create Assignments · Student Analytics |
| **Admin** | Full CRUD for Students/Teachers/Courses/Departments · Fee Management · Notices & Events · PDF Reports · Activity Logs |
| **UI/UX** | Glassmorphism · Dark/Light Mode · Charts (Chart.js) · Responsive · Sidebar + Topbar |
| **Security** | SQL Injection Prevention · CSRF (Flask-WTF ready) · Role-based Route Protection · Input Validation |

---

## 📁 Project Structure

```
college_management_system/
├── index.html                  ← Complete frontend (single-file SPA)
├── backend/
│   ├── app.py                  ← Flask REST API
│   ├── requirements.txt        ← Python dependencies
│   └── .env.example            ← Environment variables template
├── database/
│   └── schema.sql              ← Full MySQL schema + seed data
└── README.md                   ← This file
```

---

## ⚙️ Installation

### Prerequisites
- Python 3.10+
- MySQL 8.0+
- A modern browser (Chrome, Firefox, Edge)

---

### Step 1 — Database Setup

```bash
# Log in to MySQL
mysql -u root -p

# Run the schema file
mysql -u root -p < database/schema.sql
```

This creates the `vidyapeeth_cms` database with all tables, relationships, indexes, and seed data.

**Default demo credentials (seeded):**

| Role | Email | Password |
|---|---|---|
| Admin | admin@vidyapeeth.edu | Admin@123 |
| Teacher | priya.mehta@vidyapeeth.edu | Teacher@123 |
| Student | aryan.sharma@vidyapeeth.edu | Student@123 |

---

### Step 2 — Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env with your DB credentials
```

**`.env` file:**
```
DB_HOST=localhost
DB_USER=root
DB_PASS=your_mysql_password
DB_NAME=vidyapeeth_cms
SECRET_KEY=change-me-in-production
JWT_SECRET_KEY=jwt-secret-change-in-production
```

```bash
# Run the Flask server
python app.py
# API will be live at: http://localhost:5000
```

---

### Step 3 — Frontend

The frontend is a **single HTML file** — no build step needed.

```bash
# Option A: Open directly in browser
open index.html

# Option B: Serve with Python (recommended for API calls)
python -m http.server 8080
# Visit: http://localhost:8080
```

---

## 🔌 API Endpoints

### Auth
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/login` | Login (student/teacher/admin) |
| POST | `/api/auth/forgot-password` | Send OTP |
| POST | `/api/auth/reset-password` | Reset with OTP |

### Students
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/students` | List students (paginated, filterable) |
| GET | `/api/students/:id` | Get student profile |
| POST | `/api/students` | Create student (admin only) |
| PUT | `/api/students/:id` | Update student (admin only) |
| DELETE | `/api/students/:id` | Delete student (admin only) |

### Attendance
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/attendance` | Get attendance records |
| POST | `/api/attendance` | Mark attendance (teacher/admin) |

### Marks
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/marks` | Get marks (with CGPA) |
| POST | `/api/marks` | Save marks (teacher/admin) |

### Assignments
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/assignments` | List assignments |
| POST | `/api/assignments` | Create assignment (teacher) |
| POST | `/api/assignments/:id/submit` | Submit (student) |

### Fees
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/fees` | Get fee records |
| POST | `/api/fees/pay` | Record payment |

### Notices
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/notices` | List active notices |
| POST | `/api/notices` | Publish notice (admin) |
| DELETE | `/api/notices/:id` | Remove notice (admin) |

### Analytics
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/analytics/overview` | Institutional stats |
| GET | `/api/analytics/student/:id` | Student performance |

### Admin
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/logs` | Activity logs |
| GET | `/api/departments` | All departments |
| POST | `/api/departments` | Create department |
| GET | `/api/teachers` | List faculty |
| POST | `/api/teachers` | Add teacher |

---

## 🗄️ Database Schema

**Tables:** `departments` · `admins` · `teachers` · `students` · `subjects` · `attendance` · `marks` · `assignments` · `assignment_submissions` · `fees` · `notices` · `events` · `timetable` · `study_materials` · `research` · `activity_logs` · `password_reset_otps` · `hostel_rooms` · `hostel_allotments`

**Views:** `v_student_attendance_summary` · `v_student_result_summary`

---

## 🔒 Security Notes

- All passwords are hashed with **bcrypt** (12 rounds)
- API routes are protected via **JWT Bearer tokens**
- Role-based access via `@role_required` decorator
- SQL queries use **parameterized statements** (no string interpolation)
- Input validation on all POST/PUT routes
- For production: enable HTTPS, set strong `SECRET_KEY`, configure CORS origins

---

## 📊 Tech Stack

**Frontend:** HTML5 · CSS3 · Vanilla JS · Chart.js · Font Awesome  
**Backend:** Python · Flask · Flask-JWT-Extended · Flask-Bcrypt · Flask-CORS  
**Database:** MySQL 8 with Foreign Keys, Indexes, Views  

---

## 🧪 Running Tests

```bash
# Install test dependencies
pip install pytest pytest-flask

# Run tests
pytest tests/
```

---

## 📞 Support

For issues, raise a ticket in the repository or contact the CMS admin at `admin@vidyapeeth.edu`.

---

*Built with ❤️ for Vidyapeeth University — Final Year Project Quality*
