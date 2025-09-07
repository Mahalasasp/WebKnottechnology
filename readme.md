📌 Project: Campus Events Management System
1. Overview

This is a Flask-based web application that manages college campus events. It handles:

Event listing

Student registrations

Attendance tracking

Feedback collection

Analytical reports

It uses Flask (Python web framework), SQLAlchemy ORM for database management, and SQLite as the backend database. The frontend is served via HTML + JavaScript templates.

2. Tech Stack

Backend: Flask (Python), RESTful APIs

Database: SQLite with SQLAlchemy ORM

Frontend: HTML, JavaScript (fetch API for AJAX calls), Jinja2 templates

Environment: Virtualenv (venv), runs locally on http://127.0.0.1:5000

3. Database Models

The system follows a relational schema with 4 key tables:

Event

Stores event details (title, type, date, capacity, description).

Relationships: registrations (one-to-many with Registration).

Student

Stores student details (name, email – unique).

Relationships: registrations (one-to-many with Registration).

Registration

Junction table linking Student ↔ Event.

Fields: student_id, event_id, attended (boolean).

Relationships: feedback (one-to-one with Feedback).

Feedback

Linked to a single registration.

Stores a numeric rating (1–5).

4. Features & Routes
🔹 Event Management

GET /events → Fetch all events in JSON (for frontend rendering).

GET / → Render HTML page (index.html) with dynamic event listing.

🔹 Student Registration

POST /events/<event_id>/register → Register a student to a given event.

If student doesn’t exist → creates new student.

Prevents duplicate registrations.

🔹 Attendance

POST /attendance → Marks a student’s attendance for an event.

🔹 Feedback

POST /feedback → Submit feedback (rating) for a registration.

🔹 Reports / Analytics

GET /report/registrations → Total registrations per event.

GET /report/attendance → Attendance percentage per event.

GET /report/feedback → Average feedback per event.

GET /report/top-students → Top 3 most active students (by registrations).

GET /report/events/<event_type> → Filter events by type (Seminar, Workshop, Fest).

5. Frontend Flow

index.html loads → calls GET /events via JavaScript.

Events are dynamically rendered with Register buttons.

Clicking Register triggers a POST /events/<id>/register with student details.

Pop-up prompts (name, email) handle user input.

6. Key Technical Highlights

ORM-based DB design (no raw SQL, uses SQLAlchemy).

RESTful API endpoints with JSON responses.

AJAX-based frontend (fetch API for async event rendering).

One-to-many and one-to-one relationships between models.

Reports & analytics computed on-the-fly with database queries.