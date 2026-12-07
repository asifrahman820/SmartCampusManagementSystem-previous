
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from datetime import date
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from database.db_connection import db

from models.student import Student
from models.user import User
from models.attendance import Attendance
from models.timetable import Timetable
from models.booking import Booking
from models.event import CampusEvent
from models.complaint import Complaint


student = Blueprint("student", __name__)


# =====================================
# AUTHENTICATION HELPERS
# =====================================

def is_student():
    return session.get("role") == "student"


def is_staff():
    return session.get("role") == "staff"


def get_current_student():
    user_id = session.get("user_id")

    if not user_id:
        return None

    return db.session.execute(
        db.select(Student).where(
            Student.user_id == user_id
        )
    ).scalar_one_or_none()


# =====================================
# STUDENT DASHBOARD
# =====================================

@student.route("/student-dashboard")
def dashboard():

    if not is_student():
        return redirect(url_for("auth.login"))

    record = get_current_student()

    if not record:
        flash("Student profile not found.", "error")
        return redirect(url_for("auth.login"))

    student_id = record.student_id
    today = date.today()

    # Attendance
    attendance_records = db.session.execute(
        db.select(Attendance)
        .where(Attendance.student_id == student_id)
        .order_by(Attendance.attendance_date.desc())
    ).scalars().all()

    total_classes = len(attendance_records)

    present_classes = sum(
        1 for item in attendance_records
        if item.status == "Present"
    )

    absent_classes = sum(
        1 for item in attendance_records
        if item.status == "Absent"
    )

    late_classes = sum(
        1 for item in attendance_records
        if item.status == "Late"
    )

    attendance_percentage = (
        round((present_classes / total_classes) * 100, 1)
        if total_classes > 0 else 0
    )

    # Timetable
    timetable_query = db.select(Timetable).where(
        Timetable.class_date >= today
    )

    if record.course:
        timetable_query = timetable_query.where(
            Timetable.course_name == record.course
        )

    timetable_records = db.session.execute(
        timetable_query
        .order_by(
            Timetable.class_date.asc(),
            Timetable.start_time.asc()
        )
        .limit(5)
    ).scalars().all()

    total_classes_today_query = db.select(
        func.count(Timetable.timetable_id)
    ).where(
        Timetable.class_date == today
    )

    if record.course:
        total_classes_today_query = total_classes_today_query.where(
            Timetable.course_name == record.course
        )

    total_classes_today = db.session.execute(
        total_classes_today_query
    ).scalar() or 0

    # Room bookings
    booking_records = db.session.execute(
        db.select(Booking)
        .where(Booking.student_id == student_id)
        .order_by(Booking.booking_date.desc())
        .limit(5)
    ).scalars().all()

    total_bookings = db.session.execute(
        db.select(func.count(Booking.booking_id))
        .where(Booking.student_id == student_id)
    ).scalar() or 0

    pending_bookings = db.session.execute(
        db.select(func.count(Booking.booking_id))
        .where(
            Booking.student_id == student_id,
            Booking.status == "Pending"
        )
    ).scalar() or 0

    approved_bookings = db.session.execute(
        db.select(func.count(Booking.booking_id))
        .where(
            Booking.student_id == student_id,
            Booking.status == "Approved"
        )
    ).scalar() or 0

    # Upcoming campus events
    upcoming_events = db.session.execute(
        db.select(CampusEvent)
        .where(CampusEvent.event_date >= today)
        .order_by(CampusEvent.event_date.asc())
        .limit(5)
    ).scalars().all()

    total_upcoming_events = db.session.execute(
        db.select(func.count(CampusEvent.event_id))
        .where(CampusEvent.event_date >= today)
    ).scalar() or 0

    # Student complaints
    complaint_records = db.session.execute(
        db.select(Complaint)
        .where(Complaint.student_id == student_id)
        .order_by(Complaint.submitted_at.desc())
        .limit(5)
    ).scalars().all()

    total_complaints = db.session.execute(
        db.select(func.count(Complaint.complaint_id))
        .where(Complaint.student_id == student_id)
    ).scalar() or 0

    pending_complaints = db.session.execute(
        db.select(func.count(Complaint.complaint_id))
        .where(
            Complaint.student_id == student_id,
            Complaint.status == "Pending"
        )
    ).scalar() or 0

    resolved_complaints = db.session.execute(
        db.select(func.count(Complaint.complaint_id))
        .where(
            Complaint.student_id == student_id,
            Complaint.status == "Resolved"
        )
    ).scalar() or 0

    return render_template(
        "student_dashboard.html",
        student=record,
        attendance_records=attendance_records,
        total_classes=total_classes,
        present_classes=present_classes,
        absent_classes=absent_classes,
        late_classes=late_classes,
        attendance_percentage=attendance_percentage,
        timetable_records=timetable_records,
        total_classes_today=total_classes_today,
        booking_records=booking_records,
        total_bookings=total_bookings,
        pending_bookings=pending_bookings,
        approved_bookings=approved_bookings,
        upcoming_events=upcoming_events,
        total_upcoming_events=total_upcoming_events,
        complaint_records=complaint_records,
        total_complaints=total_complaints,
        pending_complaints=pending_complaints,
        resolved_complaints=resolved_complaints,
        today=today
    )


# =====================================
# STUDENT PROFILE
# =====================================

@student.route("/student/profile")
def profile():

    if not is_student():
        return redirect(url_for("auth.login"))

    record = get_current_student()

    if not record:
        flash("Student profile not found.", "error")
        return redirect(url_for("auth.login"))

    return render_template(
        "student_profile.html",
        student=record
    )


# =====================================
# UPDATE STUDENT PROFILE
# =====================================

@student.route("/student/update-profile", methods=["POST"])
def update_profile():

    if not is_student():
        return redirect(url_for("auth.login"))

    record = get_current_student()

    if not record:
        flash("Student profile not found.", "error")
        return redirect(url_for("auth.login"))

    record.phone = request.form.get("phone", "").strip()
    record.course = request.form.get("course", "").strip()

    try:
        db.session.commit()
        flash("Profile updated successfully.", "success")

    except Exception as error:
        db.session.rollback()
        print("Profile update error:", error)
        flash("Unable to update profile.", "error")

    return redirect(url_for("student.profile"))


# =====================================
# VIEW ALL STUDENTS
# STAFF ACCESS
# =====================================

@student.route("/students")
def list_students():

    if not is_staff():
        return redirect(url_for("auth.login"))

    students = db.session.execute(
        db.select(Student).order_by(Student.full_name)
    ).scalars().all()

    return render_template(
        "students.html",
        students=students,
        student=None,
        edit_mode=False
    )


# =====================================
# ADD NEW STUDENT
# STAFF ACCESS
# =====================================

@student.route("/students/add", methods=["GET", "POST"])
def add_student():

    if not is_staff():
        return redirect(url_for("auth.login"))

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        phone = request.form.get("phone", "").strip()
        course = request.form.get("course", "").strip()

        if not full_name or not email or len(password) < 8:
            flash(
                "Enter valid student details and password.",
                "error"
            )
            return redirect(url_for("student.add_student"))

        existing_user = db.session.execute(
            db.select(User).where(User.email == email)
        ).scalar_one_or_none()

        if existing_user:
            flash("Email already registered.", "error")
            return redirect(url_for("student.add_student"))

        try:
            user = User(
                full_name=full_name,
                email=email,
                role="student"
            )

            user.set_password(password)

            db.session.add(user)
            db.session.flush()

            record = Student(
                user_id=user.user_id,
                full_name=full_name,
                email=email,
                phone=phone,
                course=course
            )

            db.session.add(record)
            db.session.commit()

            flash(
                "Student account created successfully.",
                "success"
            )

        except IntegrityError:
            db.session.rollback()
            flash("Email already registered.", "error")

        except Exception as error:
            db.session.rollback()
            print("Student creation error:", error)
            flash("Unable to create student account.", "error")

        return redirect(url_for("student.list_students"))

    return render_template("register.html")


# =====================================
# EDIT STUDENT
# STAFF ACCESS
# =====================================

@student.route(
    "/students/edit/<int:student_id>",
    methods=["GET", "POST"]
)
def edit_student(student_id):

    if not is_staff():
        return redirect(url_for("auth.login"))

    record = db.get_or_404(Student, student_id)

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip()
        course = request.form.get("course", "").strip()

        if not full_name:
            flash("Student name is required.", "error")
            return redirect(
                url_for("student.edit_student", student_id=student_id)
            )

        record.full_name = full_name
        record.phone = phone
        record.course = course

        # Keep the linked user account name in sync
        user = db.session.get(User, record.user_id)

        if user:
            user.full_name = full_name

        try:
            db.session.commit()
            flash(
                "Student details updated successfully.",
                "success"
            )

        except Exception as error:
            db.session.rollback()
            print("Student update error:", error)
            flash("Unable to update student.", "error")

        return redirect(url_for("student.list_students"))

    students = db.session.execute(
        db.select(Student).order_by(Student.full_name)
    ).scalars().all()

    return render_template(
        "students.html",
        students=students,
        student=record,
        edit_mode=True
    )


# =====================================
# DELETE STUDENT
# STAFF ACCESS
# =====================================

@student.route(
    "/students/delete/<int:student_id>",
    methods=["POST"]
)
def delete_student(student_id):

    if not is_staff():
        return redirect(url_for("auth.login"))

    record = db.get_or_404(Student, student_id)

    user = db.session.get(User, record.user_id)

    try:
        db.session.delete(record)

        if user:
            db.session.delete(user)

        db.session.commit()

        flash("Student deleted successfully.", "success")

    except Exception as error:
        db.session.rollback()
        print("Student deletion error:", error)
        flash("Unable to delete student.", "error")

    return redirect(url_for("student.list_students"))
