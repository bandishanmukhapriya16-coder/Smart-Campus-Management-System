# Smart Campus Management System

A web-based campus management platform built using **Python Flask, HTML, CSS, JavaScript, and Supabase PostgreSQL**. The system helps manage students, courses, enrollments, attendance, announcements, and academic information through a role-based interface.

---

## 1. Project Description

The Smart Campus Management System is designed to simplify and organize common academic and administrative activities within an educational institution.

It provides separate access for administrators and students. Administrators can manage student records, courses, announcements, and attendance-related activities, while students can view courses, enrollments, attendance, and their profile.

The application uses Flask for server-side processing and Supabase PostgreSQL for online database storage.

## 2. Problem Statement

Many educational institutions manage academic activities using separate systems or manual processes. This can lead to:

- Difficulty maintaining student records.
- Time-consuming course and enrollment management.
- Manual attendance tracking.
- Delayed communication of campus announcements.
- Limited access to centralized academic information.

The proposed system provides a centralized web application to improve the organization and accessibility of campus information.

## 3. Objectives

- Develop a responsive campus management web application.
- Implement secure student registration and login.
- Provide role-based access for administrators and students.
- Manage courses, enrollments, and student records.
- Provide attendance management functionality.
- Publish and display campus announcements.
- Integrate Supabase PostgreSQL as the online database.
- Connect the frontend with Flask backend functionality.
- Provide clear validation and error handling.

## 4. Features

### Authentication
- Student registration.
- User login and logout.
- Session-based authentication.
- Role-based access control.

### Admin Features
- View dashboard statistics.
- Manage student records.
- Add and delete courses.
- Manage campus announcements.
- View attendance and academic information.

### Student Features
- View dashboard.
- Browse available courses.
- Enroll in courses.
- View enrolled courses.
- View attendance information.
- Manage profile information.

### General Features
- Responsive user interface.
- Navigation sidebar.
- Dashboard statistics.
- Chart-based data visualization.
- Server-side validation.
- Supabase database integration.

## 5. Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| UI Design | Responsive CSS |
| Charts | Chart.js |
| Backend | Python, Flask |
| Database | Supabase PostgreSQL |
| Database Client | Supabase Python Client |
| Authentication | Flask sessions and application-level role checks |
| Environment Configuration | python-dotenv |
| Development Tools | VS Code, Git, GitHub |
| Deployment | To be configured |

## 6. Frontend Architecture

The frontend is developed using HTML, CSS, and JavaScript.

**HTML5**
- Defines the application structure.
- Displays forms, tables, dashboard cards, and navigation.

**CSS3**
- Provides styling and responsive layouts.
- Supports desktop and mobile screen sizes.
- Maintains consistent UI components.

**JavaScript**
- Handles interactive elements.
- Supports mobile navigation.
- Communicates with backend API endpoints.

**Chart.js**
- Displays course enrollment and attendance statistics.

## 7. Backend Architecture

The backend is developed using Python Flask.

Responsibilities include:

- Handling HTTP requests and responses.
- Processing registration and login.
- Managing authenticated user sessions.
- Checking user roles and permissions.
- Performing course and student management operations.
- Processing attendance and announcements.
- Communicating with Supabase PostgreSQL.
- Providing JSON responses for dashboard analytics.

### Backend Request Flow

1. A user interacts with the frontend.
2. The browser sends a request to a Flask route.
3. Flask validates the request and checks authentication.
4. The backend communicates with Supabase.
5. Supabase returns the requested database result.
6. Flask sends a response to the frontend.
7. The frontend displays the updated information.

## 8. Supabase Integration

Supabase PostgreSQL is used as the online database for the application.

The Supabase Python client connects the Flask backend to the Supabase project.

### Integration Responsibilities

- Store registered user information.
- Retrieve student and course records.
- Store enrollment information.
- Maintain attendance records.
- Store campus announcements.
- Retrieve records for dashboard statistics.

### Database Configuration

The application uses environment variables to configure the Supabase connection.

Sensitive credentials are not stored directly in the source code.

**Note:** Supabase PostgreSQL is the intended persistent online database. The deployed application must be configured with the correct Supabase project credentials to use it.

## 9. Database Schema / Tables

The database is organized into tables for campus management.

The exact columns and relationships should match the SQL schema configured in the Supabase project.

| Table | Purpose |
|---|---|
| users | Stores user account and role information |
| students | Stores student-related information, if maintained separately |
| courses | Stores course information |
| enrollments | Stores student-course enrollment records |
| attendance | Stores attendance information |
| announcements | Stores campus announcements |

### Database Operations

The application uses database operations to:

- Insert new records.
- Retrieve existing records.
- Update supported records.
- Delete records where permitted.

## 10. Authentication and Authorization

The application uses login-based authentication and role-based authorization.

### Authentication
- Users register through the registration page.
- Registered users log in using their credentials.
- Flask sessions maintain authenticated login state.
- Logout ends the user session.

### Authorization
- Admin users can access administrative features.
- Student users can access student-specific features.
- Protected routes require authentication.
- Administrative operations are restricted to authorized users.

### Security Considerations
- Passwords must be stored using secure password hashing.
- Secrets and database credentials must be configured through environment variables.
- User input must be validated on the server.
- Administrative permissions must be checked on the backend, not only hidden in the frontend.

## 11. API Endpoints / Documentation

The following routes represent the application's main functionality. The exact HTTP methods and parameters are defined in `app.py`.

| Endpoint | Functionality |
|---|---|
| `/register` | User registration |
| `/login` | User login |
| `/logout` | User logout |
| `/dashboard` | Main dashboard |
| `/courses` | View courses |
| `/enroll` | Enroll in a course |
| `/my_courses` | View enrolled courses |
| `/attendance` | View attendance |
| `/mark_attendance` | Mark attendance |
| `/announcements` | View announcements |
| `/add_announcement` | Add an announcement |
| `/students` | View students |
| `/delete_student` | Delete a student |
| `/add_course` | Add a course |
| `/delete_course` | Delete a course |
| `/performance` | View performance information |
| `/course_analytics` | View course analytics |
| `/api/summary` | Retrieve dashboard chart data |
| `/profile` | View profile information |

### Dashboard API

The `/api/summary` endpoint provides JSON data used by the dashboard charts.

Example response structure:

```json
{
  "course_names": ["Course A", "Course B"],
  "course_enrollments": [25, 18],
  "attendance_labels": ["Present", "Absent"],
  "attendance_values": [40, 5]
}
```

The values above are illustrative examples, not actual application records.

## 12. AI Integration

**Status: Not Applicable**

The current Smart Campus Management System is a web-based campus management application. It does not currently depend on an external AI API or local large language model.

## 13. Folder Structure

The main project structure is:

```text
Smart_Campus_Management/
│
├── app.py
├── requirements.txt
├── requirements-full.txt
├── .env
├── .env.example
├── .gitignore
├── README.md
│
├── templates/
│   └── index.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   │
│   └── js/
│       └── main.js
│
├── screenshots/
│   ├── 01-login.png
│   ├── 02-register.png
│   ├── 03-dashboard.png
│   ├── 04-courses.png
│   ├── 05-attendance.png
│   ├── 06-announcements.png
│   ├── 07-students.png
│   ├── 08-profile.png
│   ├── 09-mobile.png
│   └── 10-supabase.png
│
└── supabase_schema.sql
```

Additional utility scripts, test files, and database backup files may also exist in the development project.

## 14. Installation and Setup

### Prerequisites

- Python 3.10 or later.
- Git.
- Visual Studio Code or another code editor.
- A Supabase account and project.

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

```bash
cd Smart_Campus_Management
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 3: Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 5: Configure Environment Variables

Create a `.env` file in the project root.

Add the required values using your own Supabase project credentials:

```env
SECRET_KEY=your_secure_secret_key
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_key
```

Use the exact environment variable names expected by `app.py`.

Never upload `.env` or expose database credentials publicly.

### Step 6: Configure Supabase

1. Create a Supabase project.
2. Open the SQL Editor.
3. Execute the project's `supabase_schema.sql` if it matches the application schema.
4. Verify the required tables in Table Editor.
5. Configure the connection values in `.env`.

### Step 7: Run the Application

```bash
python app.py
```

Open the following address in your browser:

```text
http://127.0.0.1:5000
```

## 15. Environment Variables

| Variable | Description |
|---|---|
| `SECRET_KEY` | Flask session security key |
| `SUPABASE_URL` | Supabase project URL |
| `SUPABASE_KEY` | Supabase API key used by the backend |

Keep credentials private and use environment variables instead of hardcoding secrets.

## 16. Screenshots

Screenshots should be captured from the actual running application.

### Login Page

![Login Page](screenshots/login.png)


### Dashboard

![Dashboard](screenshots/dashboard.png)

### Courses

![Courses](screenshots/courses.png)

### Attendance

![Attendance](screenshots/attendance.png)

### Announcements

![Announcements](screenshots/announcements.png)


### Profile

![Profile](screenshots/profile.png)

### Mobile Responsive View

![Mobile Responsive View](screenshots/mobile.png)

### Supabase Database

![Supabase Database](screenshots/supabase-tables.png)

## 17. Deployment

The application is designed as a Flask web application with Supabase PostgreSQL as its online database.

For production deployment:

1. Choose a hosting platform that supports Python Flask applications.
2. Configure the required environment variables securely.
3. Connect the application to the Supabase project.
4. Configure the production start command.
5. Enable HTTPS.
6. Test registration, login, database operations, and role permissions.
7. Verify the deployed application.

**Deployment URL:** To be added after successful deployment.

## 18. Future Enhancements

- Email notifications for campus announcements.
- Timetable and examination management.
- Improved student performance analytics.
- Course editing and advanced enrollment management.
- Export attendance reports.
- Additional dashboard visualizations.
- Improved audit logs and security monitoring.
- Optional AI-powered campus assistance.

## 19. References

- Flask Documentation: https://flask.palletsprojects.com/
- Python Documentation: https://docs.python.org/3/
- Supabase Documentation: https://supabase.com/docs
- PostgreSQL Documentation: https://www.postgresql.org/docs/
- MDN Web Docs: https://developer.mozilla.org/
- Chart.js Documentation: https://www.chartjs.org/docs/

## 20. GitHub Repository


**Project Repository:** https://github.com/bandishanmukhapriya16-coder/Smart-Campus-Management-System.git

The repository contains the project source code, setup instructions, configuration template, database schema, and application screenshots.

---

**Project:** Smart Campus Management System  
**Backend:** Python Flask  
**Database:** Supabase PostgreSQL  
**Frontend:** HTML, CSS, JavaScript  
**Visualization:** Chart.js
