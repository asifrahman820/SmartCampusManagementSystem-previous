
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from sqlalchemy.exc import IntegrityError

from database.db_connection import db
from models.user import User
from models.student import Student


auth = Blueprint("auth", __name__)


# ==========================================
# STUDENT REGISTRATION
# ==========================================

@auth.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        full_name = request.form.get(
            "full_name", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get("password", "")

        phone = request.form.get(
            "phone", ""
        ).strip()

        course = request.form.get(
            "course", ""
        ).strip()

        if not full_name or not email or not password:
            flash("Complete all required fields.", "error")
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash(
                "Password must contain at least 8 characters.",
                "error"
            )
            return redirect(url_for("auth.register"))

        existing_user = db.session.execute(
            db.select(User).where(User.email == email)
        ).scalar_one_or_none()

        if existing_user:
            flash("Email already registered.", "error")
            return redirect(url_for("auth.register"))

        try:

            user = User(
                full_name=full_name,
                email=email,
                role="student"
            )

            user.set_password(password)

            db.session.add(user)
            db.session.flush()

            student_record = Student(
                user_id=user.user_id,
                full_name=full_name,
                email=email,
                phone=phone,
                course=course
            )

            db.session.add(student_record)

            db.session.commit()

            flash(
                "Registration successful. Please log in.",
                "success"
            )

            return redirect(url_for("auth.login"))

        except IntegrityError:

            db.session.rollback()

            flash(
                "This email is already registered.",
                "error"
            )

        except Exception as error:

            db.session.rollback()

            print("Registration error:", error)

            flash(
                "Registration could not be completed.",
                "error"
            )

    return render_template("register.html")


# ==========================================
# LOGIN
# ==========================================

@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        user = db.session.execute(
            db.select(User).where(User.email == email)
        ).scalar_one_or_none()

        if user and user.check_password(password):

            # Clear any previous session data
            session.clear()

            # Store authenticated user information
            session["user_id"] = user.user_id
            session["user_name"] = user.full_name
            session["role"] = user.role

            session.permanent = True

            flash("Login successful.", "success")

            if user.role == "student":

                return redirect(
                    url_for("student.dashboard")
                )

            elif user.role == "staff":

                return redirect(
                    url_for("staff.dashboard")
                )

        flash(
            "Invalid email or password.",
            "error"
        )

    return render_template("login.html")


# ==========================================
# LOGOUT
# ==========================================

@auth.route("/logout", methods=["POST"])
def logout():

    # Clear all authenticated user information
    session.clear()

    # Return user to login page
    response = redirect(
        url_for("auth.login"),
        code=303
    )

    flash(
        "You have been logged out successfully.",
        "success"
    )

    return response
