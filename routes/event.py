
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, session, flash
)
from datetime import date
from database.db_connection import db
from models.event import CampusEvent

event = Blueprint("event", __name__)


def staff_access():
    return session.get("role") == "staff"


@event.route("/events")
def list_events():

    if session.get("role") not in ["student", "staff"]:
        return redirect(url_for("auth.login"))

    events = db.session.execute(
        db.select(CampusEvent).order_by(
            CampusEvent.event_date
        )
    ).scalars().all()

    return render_template("events.html", events=events)


@event.route("/events/add", methods=["POST"])
def add_event():

    if not staff_access():
        return redirect(url_for("auth.login"))

    try:
        name = request.form.get("event_name", "").strip()
        description = request.form.get("description", "").strip()
        location = request.form.get("location", "").strip()

        event_date = date.fromisoformat(
            request.form.get("event_date")
        )

        if not name:
            flash("Event name is required.", "error")
            return redirect(url_for("event.list_events"))

        if event_date < date.today():
            flash("Event date cannot be in the past.", "error")
            return redirect(url_for("event.list_events"))

        record = CampusEvent(
            event_name=name,
            description=description,
            event_date=event_date,
            location=location
        )

        db.session.add(record)
        db.session.commit()

        flash("Campus event created successfully.", "success")

    except ValueError:
        flash("Invalid event date.", "error")

    except Exception:
        db.session.rollback()
        flash("Unable to create event.", "error")

    return redirect(url_for("event.list_events"))


@event.route(
    "/events/edit/<int:event_id>",
    methods=["GET", "POST"]
)
def edit_event(event_id):

    if not staff_access():
        return redirect(url_for("auth.login"))

    record = db.get_or_404(CampusEvent, event_id)

    if request.method == "POST":

        try:
            record.event_name = request.form.get(
                "event_name", ""
            ).strip()

            record.description = request.form.get(
                "description", ""
            ).strip()

            record.location = request.form.get(
                "location", ""
            ).strip()

            record.event_date = date.fromisoformat(
                request.form.get("event_date")
            )

            if not record.event_name:
                flash("Event name is required.", "error")
                return redirect(
                    url_for("event.edit_event", event_id=event_id)
                )

            db.session.commit()
            flash("Event updated successfully.", "success")

        except ValueError:
            db.session.rollback()
            flash("Invalid event date.", "error")

        except Exception:
            db.session.rollback()
            flash("Unable to update event.", "error")

        return redirect(url_for("event.list_events"))

    return render_template(
        "events.html",
        events=[record],
        edit_mode=True,
        edit_event=record
    )


@event.route("/events/delete/<int:event_id>", methods=["POST"])
def delete_event(event_id):

    if not staff_access():
        return redirect(url_for("auth.login"))

    record = db.get_or_404(CampusEvent, event_id)

    try:
        db.session.delete(record)
        db.session.commit()

        flash("Event deleted successfully.", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to delete event.", "error")

    return redirect(url_for("event.list_events"))
