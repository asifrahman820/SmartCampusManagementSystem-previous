
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, session, flash
)
from database.db_connection import db
from models.staff import Staff
from models.user import User

staff = Blueprint("staff", __name__)


def require_staff():
    return session.get("role") == "staff"


@staff.route("/staff-dashboard")
def dashboard():

    if not require_staff():
        return redirect(url_for("auth.login"))

    record = db.session.execute(
        db.select(Staff).where(
            Staff.user_id == session.get("user_id")
        )
    ).scalar_one_or_none()

    return render_template(
        "staff_dashboard.html",
        staff=record
    )


@staff.route("/staff/manage")
def manage_staff():

    if not require_staff():
        return redirect(url_for("auth.login"))

    records = db.session.execute(
        db.select(Staff).order_by(Staff.full_name)
    ).scalars().all()

    return render_template(
        "staff_management.html",
        staff_members=records
    )


@staff.route("/staff/add", methods=["GET", "POST"])
def add_staff():

    if not require_staff():
        return redirect(url_for("auth.login"))

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        phone = request.form.get("phone", "").strip()
        department = request.form.get("department", "").strip()

        if not full_name or not email or len(password) < 8:
            flash("Enter valid staff details and password.", "error")
            return redirect(url_for("staff.add_staff"))

        existing = db.session.execute(
            db.select(User).where(User.email == email)
        ).scalar_one_or_none()

        if existing:
            flash("Email already registered.", "error")
            return redirect(url_for("staff.add_staff"))

        try:
            user = User(
                full_name=full_name,
                email=email,
                role="staff"
            )

            user.set_password(password)

            db.session.add(user)
            db.session.flush()

            record = Staff(
                user_id=user.user_id,
                full_name=full_name,
                email=email,
                phone=phone,
                department=department
            )

            db.session.add(record)
            db.session.commit()

            flash("Staff account created successfully.", "success")

        except Exception:
            db.session.rollback()
            flash("Unable to create staff account.", "error")

        return redirect(url_for("staff.manage_staff"))

    return render_template("staff_form.html")


@staff.route("/staff/edit/<int:staff_id>", methods=["GET", "POST"])
def edit_staff(staff_id):

    if not require_staff():
        return redirect(url_for("auth.login"))

    record = db.get_or_404(Staff, staff_id)

    if request.method == "POST":

        record.full_name = request.form.get("full_name", "").strip()
        record.phone = request.form.get("phone", "").strip()
        record.department = request.form.get("department", "").strip()

        try:
            db.session.commit()
            flash("Staff details updated successfully.", "success")

        except Exception:
            db.session.rollback()
            flash("Unable to update staff details.", "error")

        return redirect(url_for("staff.manage_staff"))

    return render_template("staff_form.html", staff=record)


@staff.route("/staff/delete/<int:staff_id>", methods=["POST"])
def delete_staff(staff_id):

    if not require_staff():
        return redirect(url_for("auth.login"))

    record = db.get_or_404(Staff, staff_id)

    if record.user_id == session.get("user_id"):
        flash("You cannot delete your own account.", "error")
        return redirect(url_for("staff.manage_staff"))

    user = db.session.get(User, record.user_id)

    try:
        db.session.delete(record)

        if user:
            db.session.delete(user)

        db.session.commit()

        flash("Staff account deleted successfully.", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to delete staff account.", "error")

    return redirect(url_for("staff.manage_staff"))
