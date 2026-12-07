
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, session, flash
)
from database.db_connection import db
from models.complaint import Complaint
from models.student import Student

complaint = Blueprint("complaint", __name__)


def get_student():
    return db.session.execute(
        db.select(Student).where(
            Student.user_id == session.get("user_id")
        )
    ).scalar_one_or_none()


@complaint.route("/complaints")
def list_complaints():

    role = session.get("role")

    if role not in ["student", "staff"]:
        return redirect(url_for("auth.login"))

    query = db.select(Complaint).order_by(
        Complaint.submitted_at.desc()
    )

    if role == "student":

        student = get_student()

        if not student:
            flash("Student profile not found.", "error")
            return redirect(url_for("student.dashboard"))

        query = query.where(
            Complaint.student_id == student.student_id
        )

    records = db.session.execute(query).scalars().all()

    return render_template(
        "complaints.html",
        records=records
    )


@complaint.route("/complaints/add", methods=["POST"])
def add_complaint():

    if session.get("role") != "student":
        return redirect(url_for("auth.login"))

    student = get_student()

    if not student:
        flash("Student profile not found.", "error")
        return redirect(url_for("student.dashboard"))

    subject = request.form.get("subject", "").strip()
    description = request.form.get("description", "").strip()

    if not subject or not description:
        flash("Complete all complaint fields.", "error")
        return redirect(url_for("complaint.list_complaints"))

    try:
        record = Complaint(
            student_id=student.student_id,
            subject=subject,
            description=description,
            status="Pending"
        )

        db.session.add(record)
        db.session.commit()

        flash("Complaint submitted successfully.", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to submit complaint.", "error")

    return redirect(url_for("complaint.list_complaints"))


@complaint.route(
    "/complaints/update/<int:complaint_id>",
    methods=["POST"]
)
def update_complaint(complaint_id):

    if session.get("role") != "staff":
        return redirect(url_for("auth.login"))

    record = db.get_or_404(Complaint, complaint_id)

    status = request.form.get("status")

    allowed_statuses = [
        "Pending",
        "In Progress",
        "Resolved"
    ]

    if status not in allowed_statuses:
        flash("Invalid complaint status.", "error")
        return redirect(url_for("complaint.list_complaints"))

    try:
        record.status = status
        db.session.commit()

        flash("Complaint status updated successfully.", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to update complaint.", "error")

    return redirect(url_for("complaint.list_complaints"))


@complaint.route(
    "/complaints/edit/<int:complaint_id>",
    methods=["POST"]
)
def edit_complaint(complaint_id):

    if session.get("role") != "student":
        return redirect(url_for("auth.login"))

    record = db.get_or_404(Complaint, complaint_id)
    student = get_student()

    if not student or record.student_id != student.student_id:
        flash("You cannot edit another student's complaint.", "error")
        return redirect(url_for("complaint.list_complaints"))

    if record.status != "Pending":
        flash("Only pending complaints can be edited.", "error")
        return redirect(url_for("complaint.list_complaints"))

    subject = request.form.get("subject", "").strip()
    description = request.form.get("description", "").strip()

    if not subject or not description:
        flash("Complete all complaint fields.", "error")
        return redirect(url_for("complaint.list_complaints"))

    try:
        record.subject = subject
        record.description = description

        db.session.commit()

        flash("Complaint updated successfully.", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to update complaint.", "error")

    return redirect(url_for("complaint.list_complaints"))


@complaint.route(
    "/complaints/delete/<int:complaint_id>",
    methods=["POST"]
)
def delete_complaint(complaint_id):

    role = session.get("role")

    if role not in ["student", "staff"]:
        return redirect(url_for("auth.login"))

    record = db.get_or_404(Complaint, complaint_id)

    if role == "student":

        student = get_student()

        if not student or record.student_id != student.student_id:
            flash("You cannot delete another student's complaint.", "error")
            return redirect(url_for("complaint.list_complaints"))

        if record.status != "Pending":
            flash("Only pending complaints can be deleted.", "error")
            return redirect(url_for("complaint.list_complaints"))

    try:
        db.session.delete(record)
        db.session.commit()

        flash("Complaint deleted successfully.", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to delete complaint.", "error")

    return redirect(url_for("complaint.list_complaints"))
