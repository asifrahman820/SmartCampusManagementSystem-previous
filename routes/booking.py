
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, session, flash
)
from datetime import date, time
from sqlalchemy import and_
from database.db_connection import db
from models.booking import Booking
from models.student import Student

booking = Blueprint("booking", __name__)


def get_student():
    return db.session.execute(
        db.select(Student).where(
            Student.user_id == session.get("user_id")
        )
    ).scalar_one_or_none()


def has_conflict(record, exclude_id=None):

    query = db.select(Booking).where(
        Booking.room_number == record.room_number,
        Booking.booking_date == record.booking_date,
        Booking.status == "Approved",
        Booking.start_time < record.end_time,
        Booking.end_time > record.start_time
    )

    if exclude_id is not None:
        query = query.where(
            Booking.booking_id != exclude_id
        )

    return db.session.execute(
        query.limit(1)
    ).scalar_one_or_none() is not None


@booking.route("/bookings")
def list_bookings():

    role = session.get("role")

    if role not in ["student", "staff"]:
        return redirect(url_for("auth.login"))

    query = db.select(Booking).order_by(
        Booking.booking_date.desc()
    )

    if role == "student":

        student = get_student()

        if not student:
            flash("Student profile not found.", "error")
            return redirect(url_for("student.dashboard"))

        query = query.where(
            Booking.student_id == student.student_id
        )

    records = db.session.execute(query).scalars().all()

    return render_template("bookings.html", records=records)


@booking.route("/bookings/add", methods=["POST"])
def add_booking():

    if session.get("role") != "student":
        return redirect(url_for("auth.login"))

    student = get_student()

    if not student:
        flash("Student profile not found.", "error")
        return redirect(url_for("student.dashboard"))

    try:
        room = request.form.get("room_number", "").strip()

        booking_date = date.fromisoformat(
            request.form.get("booking_date")
        )

        start = time.fromisoformat(
            request.form.get("start_time")
        )

        end = time.fromisoformat(
            request.form.get("end_time")
        )

        if not room or booking_date < date.today() or end <= start:
            flash("Invalid booking details.", "error")
            return redirect(url_for("booking.list_bookings"))

        record = Booking(
            student_id=student.student_id,
            room_number=room,
            booking_date=booking_date,
            start_time=start,
            end_time=end,
            status="Pending"
        )

        db.session.add(record)
        db.session.commit()

        flash("Booking request submitted successfully.", "success")

    except ValueError:
        flash("Invalid booking date or time.", "error")

    except Exception:
        db.session.rollback()
        flash("Unable to submit booking.", "error")

    return redirect(url_for("booking.list_bookings"))


@booking.route(
    "/bookings/update/<int:booking_id>",
    methods=["POST"]
)
def update_booking(booking_id):

    if session.get("role") != "staff":
        return redirect(url_for("auth.login"))

    record = db.get_or_404(Booking, booking_id)

    status = request.form.get("status")

    if status not in ["Pending", "Approved", "Rejected"]:
        flash("Invalid booking status.", "error")
        return redirect(url_for("booking.list_bookings"))

    if status == "Approved":

        if has_conflict(record, exclude_id=record.booking_id):
            flash(
                "This room is already booked during the selected time.",
                "error"
            )
            return redirect(url_for("booking.list_bookings"))

    try:
        record.status = status
        db.session.commit()

        flash("Booking status updated successfully.", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to update booking.", "error")

    return redirect(url_for("booking.list_bookings"))


@booking.route(
    "/bookings/delete/<int:booking_id>",
    methods=["POST"]
)
def delete_booking(booking_id):

    role = session.get("role")

    if role not in ["student", "staff"]:
        return redirect(url_for("auth.login"))

    record = db.get_or_404(Booking, booking_id)

    if role == "student":
        student = get_student()

        if not student or record.student_id != student.student_id:
            flash("You cannot delete another student's booking.", "error")
            return redirect(url_for("booking.list_bookings"))

        if record.status == "Approved":
            flash("Contact staff to cancel an approved booking.", "error")
            return redirect(url_for("booking.list_bookings"))

    try:
        db.session.delete(record)
        db.session.commit()

        flash("Booking deleted successfully.", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to delete booking.", "error")

    return redirect(url_for("booking.list_bookings"))
