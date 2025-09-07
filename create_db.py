from app import db, Event, Student, app

with app.app_context():
    # create tables
    db.create_all()

    # optional: add some sample events
    if not Event.query.first():
        event1 = Event(
            title="Tech Talk",
            type="Seminar",
            date="2025-09-15",
            capacity=100,
            description="A seminar on latest tech trends"
        )
        event2 = Event(
            title="Hackathon",
            type="Workshop",
            date="2025-09-20",
            capacity=200,
            description="24-hour coding hackathon"
        )
        event3 = Event(
            title="Cultural Fest",
            type="Fest",
            date="2025-09-25",
            capacity=500,
            description="Annual college fest with music and dance"
        )

        db.session.add_all([event1, event2, event3])
        db.session.commit()
        print("Sample events added!")

    print("Database initialized successfully!")
