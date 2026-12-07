
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, session, flash
)
from datetime import date
from database.db_connection import db
from models.attendance import Attendance
from models.student import Student

attendance = Blueprint("attendance", __name__)


def staff_access():
    return session.get("role") == "staff"


def get_student():
    return db.session.execute(
        db.select(Student).where(
            Student.user_id == session.get("user_id")
        )
    ).scalar_one_or_none()


@attendance.route("/attendance")
def list_attendance():

    role = session.get("role")

    if role not in ["student", "staff"]:
        return redirect(url_for("auth.login"))

    if role == "staff":

        records = db.session.execute(
            db.select(Attendance).order_by(
                Attendance.attendance_date.desc()
            )
        ).scalars().all()

        students = db.session.execute(
            db.select(Student).order_by(Student.full_name)
        ).scalars().all()

    else:

        student = get_student()

        if not student:
            flash("Student profile not found.", "error")
            return redirect(url_for("student.dashboard"))

        records = db.session.execute(
            db.select(Attendance).where(
                Attendance.student_id == student.student_id
            ).order_by(Attendance.attendance_date.desc())
        ).scalars().all()

        students = []

    return render_template(
        "attendance.html",
        records=records,
        students=students
    )


@attendance.route("/attendance/add", methods=["POST"])
def add_attendance():

    if not staff_access():
        return redirect(url_for("auth.login"))

    student_id = request.form.get("student_id", type=int)
    date_value = request.form.get("attendance_date")
    status = request.form.get("status")

    if not student_id or not date_value:
        flash("Complete all attendance fields.", "error")
        return redirect(url_for("attendance.list_attendance"))

    if status not in ["Present", "Absent", "Late"]:
        flash("Invalid attendance status.", "error")
        return redirect(url_for("attendance.list_attendance"))

    student = db.session.get(Student, student_id)

    if not student:
        flash("Student not found.", "error")
        return redirect(url_for("attendance.list_attendance"))

    try:
        record_date = date.fromisoformat(date_value)

        existing = db.session.execute(
            db.select(Attendance).where(
                Attendance.student_id == student_id,
                Attendance.attendance_date == record_date
            )
        ).scalar_one_or_none()

        if existing:
            flash("Attendance already exists for this date.", "error")
            return redirect(url_for("attendance.list_attendance"))

        record = Attendance(
            student_id=student_id,
            attendance_date=record_date,
            status=status
        )

        db.session.add(record)
        db.session.commit()

        flash("Attendance recorded successfully.", "success")

    except ValueError:
        flash("Invalid date format.", "error")

    except Exception:
        db.session.rollback()
        flash("Unable to save attendance.", "error")

    return redirect(url_for("attendance.list_attendance"))


@attendance.route(
    "/attendance/edit/<int:attendance_id>",
    methods=["POST"]
)
def edit_attendance(attendance_id):

    if not staff_access():
        return redirect(url_for("auth.login"))

    record = db.get_or_404(Attendance, attendance_id)

    status = request.form.get("status")

    if status not in ["Present", "Absent", "Late"]:
        flash("Invalid attendance status.", "error")
        return redirect(url_for("attendance.list_attendance"))

    try:
        record.status = status
        db.session.commit()

        flash("Attendance updated successfully.", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to update attendance.", "error")

    return redirect(url_for("attendance.list_attendance"))


@attendance.route(
    "/attendance/delete/<int:attendance_id>",
    methods=["POST"]
)
def delete_attendance(attendance_id):

    if not staff_access():
        return redirect(url_for("auth.login"))

    record = db.get_or_404(Attendance, attendance_id)

    try:
        db.session.delete(record)
        db.session.commit()

        flash("Attendance deleted successfully.", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to delete attendance.", "error")

    return redirect(url_for("attendance.list_attendance"))
