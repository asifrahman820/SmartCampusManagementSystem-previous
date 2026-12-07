
import pytest

from app import create_app
from config import Config
from database.db_connection import db
from models.user import User
from models.student import Student


# TEST APPLICATION SETUP

@pytest.fixture
def app(monkeypatch):

    monkeypatch.setattr(
        Config,
        "SQLALCHEMY_DATABASE_URI",
        "sqlite:///:memory:"
    )

    monkeypatch.setattr(
        Config,
        "SECRET_KEY",
        "test-secret-key"
    )

    application = create_app()

    application.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False
    )

    with application.app_context():
        db.create_all()

        yield application

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


# HELPER: CREATE STUDENT

def create_student():

    user = User(
        full_name="Test Student",
        email="student@test.com",
        role="student"
    )

    user.set_password("Student123")

    db.session.add(user)
    db.session.flush()

    student = Student(
        user_id=user.user_id,
        full_name="Test Student",
        email="student@test.com",
        phone="9876543210",
        course="Computer Science"
    )

    db.session.add(student)
    db.session.commit()

    return user


# HELPER: CREATE STAFF

def create_staff():

    from models.staff import Staff

    user = User(
        full_name="Test Staff",
        email="staff@test.com",
        role="staff"
    )

    user.set_password("Staff12345")

    db.session.add(user)
    db.session.flush()

    staff_member = Staff(
        user_id=user.user_id,
        full_name="Test Staff",
        email="staff@test.com",
        phone="9876543211",
        department="IT Department"
    )

    db.session.add(staff_member)
    db.session.commit()

    return user


# HELPER: STUDENT LOGIN

def login_student(client):

    return client.post(
        "/login",
        data={
            "email": "student@test.com",
            "password": "Student123"
        }
    )


# HELPER: STAFF LOGIN

def login_staff(client):

    return client.post(
        "/login",
        data={
            "email": "staff@test.com",
            "password": "Staff12345"
        }
    )


# TC01: STUDENT LOGIN

def test_student_login(client):

    create_student()

    response = login_student(client)

    assert response.status_code == 302
    assert response.location.endswith("/student-dashboard")

    dashboard = client.get("/student-dashboard")

    assert dashboard.status_code == 200
    assert b"Student Dashboard" in dashboard.data


# TC02: STAFF LOGIN

def test_staff_login(client):

    create_staff()

    response = login_staff(client)

    assert response.status_code == 302
    assert response.location.endswith("/staff-dashboard")

    dashboard = client.get("/staff-dashboard")

    assert dashboard.status_code == 200
    assert b"Staff Dashboard" in dashboard.data


# TC03: ADD STUDENT

def test_add_student(client, app):

    create_staff()
    login_staff(client)

    response = client.post(
        "/students/add",
        data={
            "full_name": "New Test Student",
            "email": "newstudent@test.com",
            "password": "Password123",
            "phone": "9876543212",
            "course": "Information Technology"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():

        student = db.session.execute(
            db.select(Student).where(
                Student.email == "newstudent@test.com"
            )
        ).scalar_one_or_none()

        assert student is not None
        assert student.full_name == "New Test Student"


# TC04: RECORD ATTENDANCE

def test_record_attendance(client):

    from models.attendance import Attendance

    create_staff()
    student = create_student()

    login_staff(client)

    response = client.post(
        "/attendance/add",
        data={
            "student_id": student.student_profile.student_id,
            "attendance_date": "2026-11-24",
            "status": "Present"
        },
        follow_redirects=True
    )

    assert response.status_code == 200


# TC05: UPDATE STUDENT PROFILE

def test_update_profile(client, app):

    create_student()
    login_student(client)

    response = client.post(
        "/student/update-profile",
        data={
            "phone": "9999999999",
            "course": "Data Science"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():

        student = db.session.execute(
            db.select(Student).where(
                Student.email == "student@test.com"
            )
        ).scalar_one_or_none()

        assert student is not None
        assert student.phone == "9999999999"
        assert student.course == "Data Science"


# TC06: SUBMIT COMPLAINT

def test_submit_complaint(client):

    create_student()
    login_student(client)

    response = client.post(
        "/complaints/add",
        data={
            "subject": "Classroom Issue",
            "description": "The classroom projector is not working."
        },
        follow_redirects=True
    )

    assert response.status_code == 200


# TC07: BOOK A ROOM

def test_book_room(client):

    create_student()
    login_student(client)

    response = client.post(
        "/bookings/add",
        data={
            "room_name": "Room 101",
            "booking_date": "2026-11-25",
            "start_time": "10:00",
            "end_time": "11:00"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
