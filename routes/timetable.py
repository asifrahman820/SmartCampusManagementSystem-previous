
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, session, flash
)
from datetime import date, time
from database.db_connection import db
from models.timetable import Timetable

timetable = Blueprint("timetable", __name__)


def staff_access():
    return session.get("role") == "staff"


@timetable.route("/timetable")
def list_timetable():

    if session.get("role") not in ["student", "staff"]:
        return redirect(url_for("auth.login"))

    records = db.session.execute(
        db.select(Timetable).order_by(
            Timetable.class_date,
            Timetable.start_time
        )
    ).scalars().all()

    return render_template("timetable.html", records=records)


@timetable.route("/timetable/add", methods=["GET", "POST"])
def add_timetable():

    if not staff_access():
        return redirect(url_for("auth.login"))

    if request.method == "POST":

        try:
            course = request.form.get("course_name", "").strip()
            subject = request.form.get("subject", "").strip()
            room = request.form.get("room_number", "").strip()

            class_date = date.fromisoformat(
                request.form.get("class_date")
            )

            start = time.fromisoformat(
                request.form.get("start_time")
            )

            end = time.fromisoformat(
                request.form.get("end_time")
            )

            if not course or not subject:
                flash("Course and subject are required.", "error")
                return redirect(url_for("timetable.add_timetable"))

            if end <= start:
                flash("End time must be later than start time.", "error")
                return redirect(url_for("timetable.add_timetable"))

            record = Timetable(
                course_name=course,
                subject=subject,
                room_number=room,
                class_date=class_date,
                start_time=start,
                end_time=end
            )

            db.session.add(record)
            db.session.commit()

            flash("Timetable created successfully.", "success")

            return redirect(url_for("timetable.list_timetable"))

        except ValueError:
            flash("Invalid date or time.", "error")

        except Exception:
            db.session.rollback()
            flash("Unable to create timetable.", "error")

    return render_template("timetable.html", records=[])


@timetable.route(
    "/timetable/edit/<int:timetable_id>",
    methods=["GET", "POST"]
)
def edit_timetable(timetable_id):

    if not staff_access():
        return redirect(url_for("auth.login"))

    record = db.get_or_404(Timetable, timetable_id)

    if request.method == "POST":

        try:
            record.course_name = request.form.get(
                "course_name", ""
            ).strip()

            record.subject = request.form.get(
                "subject", ""
            ).strip()

            record.room_number = request.form.get(
                "room_number", ""
            ).strip()

            record.class_date = date.fromisoformat(
                request.form.get("class_date")
            )

            record.start_time = time.fromisoformat(
                request.form.get("start_time")
            )

            record.end_time = time.fromisoformat(
                request.form.get("end_time")
            )

            if not record.course_name or not record.subject:
                flash("Course and subject are required.", "error")
                return redirect(
                    url_for("timetable.edit_timetable", timetable_id=timetable_id)
                )

            if record.end_time <= record.start_time:
                flash("End time must be later than start time.", "error")
                return redirect(
                    url_for("timetable.edit_timetable", timetable_id=timetable_id)
                )

            db.session.commit()
            flash("Timetable updated successfully.", "success")

        except ValueError:
            db.session.rollback()
            flash("Invalid date or time.", "error")

        except Exception:
            db.session.rollback()
            flash("Unable to update timetable.", "error")

        return redirect(url_for("timetable.list_timetable"))

    return render_template(
        "timetable.html",
        records=[record],
        edit_mode=True,
        edit_record=record
    )


@timetable.route(
    "/timetable/delete/<int:timetable_id>",
    methods=["POST"]
)
def delete_timetable(timetable_id):

    if not staff_access():
        return redirect(url_for("auth.login"))

    record = db.get_or_404(Timetable, timetable_id)

    try:
        db.session.delete(record)
        db.session.commit()

        flash("Timetable deleted successfully.", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to delete timetable.", "error")

    return redirect(url_for("timetable.list_timetable"))
