from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


# ------------------ MODELS ------------------

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # Workshop/Fest/Seminar
    date = db.Column(db.String(50))
    capacity = db.Column(db.Integer, default=0)
    description = db.Column(db.String(500))
    registrations = db.relationship('Registration', backref='event', lazy=True)


class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    registrations = db.relationship('Registration', backref='student', lazy=True)


class Registration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    attended = db.Column(db.Boolean, default=False)
    feedback = db.relationship('Feedback', backref='registration', uselist=False)


class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    rating = db.Column(db.Integer, nullable=False)  # 1–5
    registration_id = db.Column(db.Integer, db.ForeignKey('registration.id'), nullable=False)


# ------------------ ROUTES ------------------

@app.route("/")
def home():
    events = Event.query.all()
    return render_template("index.html", events=events)


# 🔹 Get all events (for frontend JS)
@app.route("/events")
def get_events():
    events = Event.query.all()
    return jsonify([{
        "id": e.id,
        "title": e.title,
        "type": e.type,
        "date": e.date,
        "capacity": e.capacity,
        "description": e.description
    } for e in events])


# 🔹 Register student for specific event
@app.route("/events/<int:event_id>/register", methods=["POST"])
def register_for_event(event_id):
    data = request.get_json()
    student_name = data.get("name")
    email = data.get("email")

    student = Student.query.filter_by(email=email).first()
    if not student:
        student = Student(name=student_name, email=email)
        db.session.add(student)
        db.session.commit()

    existing = Registration.query.filter_by(student_id=student.id, event_id=event_id).first()
    if existing:
        return jsonify({"message": "Already registered"}), 200

    registration = Registration(student_id=student.id, event_id=event_id)
    db.session.add(registration)
    db.session.commit()

    return jsonify({"message": f"{student.name} registered for event {event_id}"})


# Existing route: Mark attendance
@app.route("/attendance", methods=["POST"])
def mark_attendance():
    data = request.get_json()
    registration_id = data.get("registration_id")
    registration = Registration.query.get(registration_id)

    if registration:
        registration.attended = True
        db.session.commit()
        return jsonify({"message": "Attendance marked"})
    return jsonify({"error": "Registration not found"}), 404


# Existing route: Submit feedback
@app.route("/feedback", methods=["POST"])
def submit_feedback():
    data = request.get_json()
    registration_id = data.get("registration_id")
    rating = data.get("rating")

    registration = Registration.query.get(registration_id)
    if not registration:
        return jsonify({"error": "Registration not found"}), 404

    feedback = Feedback(rating=rating, registration_id=registration_id)
    db.session.add(feedback)
    db.session.commit()

    return jsonify({"message": "Feedback submitted"})


# ------------------ REPORTS ------------------

@app.route("/report/registrations")
def report_registrations():
    results = (
        db.session.query(Event.title, db.func.count(Registration.id))
        .join(Registration, Event.id == Registration.event_id, isouter=True)
        .group_by(Event.id)
        .all()
    )
    return jsonify(dict(results))


@app.route("/report/attendance")
def report_attendance():
    results = []
    events = Event.query.all()
    for event in events:
        total_regs = len(event.registrations)
        attended = sum(1 for r in event.registrations if r.attended)
        percentage = (attended / total_regs * 100) if total_regs > 0 else 0
        results.append({"event": event.title, "attendance_percentage": percentage})
    return jsonify(results)


@app.route("/report/feedback")
def report_feedback():
    results = []
    events = Event.query.all()
    for event in events:
        ratings = [r.feedback.rating for r in event.registrations if r.feedback]
        avg = sum(ratings) / len(ratings) if ratings else 0
        results.append({"event": event.title, "average_feedback": avg})
    return jsonify(results)


@app.route("/report/top-students")
def report_top_students():
    results = (
        db.session.query(Student.name, db.func.count(Registration.id).label("count"))
        .join(Registration)
        .group_by(Student.id)
        .order_by(db.desc("count"))
        .limit(3)
        .all()
    )
    return jsonify([{"student": name, "registrations": count} for name, count in results])


@app.route("/report/events/<event_type>")
def filter_events(event_type):
    events = Event.query.filter_by(type=event_type).all()
    return jsonify([{"id": e.id, "title": e.title, "date": e.date} for e in events])


# ------------------ MAIN ------------------

if __name__ == "__main__":
    app.run(debug=True)
