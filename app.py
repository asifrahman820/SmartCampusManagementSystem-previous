
from flask import Flask, render_template
from flask_wtf.csrf import CSRFProtect
from config import Config
from database.db_connection import db

# Import all models
from models.user import User
from models.student import Student
from models.staff import Staff
from models.attendance import Attendance
from models.timetable import Timetable
from models.booking import Booking
from models.event import CampusEvent
from models.complaint import Complaint

# Import all blueprints
from routes.auth import auth
from routes.student import student
from routes.staff import staff
from routes.attendance import attendance
from routes.timetable import timetable
from routes.booking import booking
from routes.event import event
from routes.complaint import complaint

csrf = CSRFProtect()


def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)
    if not app.config["SECRET_KEY"]:
        raise RuntimeError("Set SECRET_KEY before starting SmartCampus.")

    db.init_app(app)
    csrf.init_app(app)

    # Register blueprints
    app.register_blueprint(auth)
    app.register_blueprint(student)
    app.register_blueprint(staff)
    app.register_blueprint(attendance)
    app.register_blueprint(timetable)
    app.register_blueprint(booking)
    app.register_blueprint(event)
    app.register_blueprint(complaint)

    @app.route("/")
    def home():
        return render_template("index.html")

    @app.route("/health")
    def health():

        try:
            db.session.execute(db.text("SELECT 1"))

            return {
                "status": "success",
                "message": "MySQL connection successful."
            }, 200

        except Exception:
            db.session.rollback()

            return {
                "status": "error",
                "message": "Database connection failed."
            }, 503

    @app.errorhandler(403)
    def forbidden(error):
        return render_template(
            "error.html",
            error_code=403,
            error_message="You are not authorised to access this page."
        ), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template(
            "error.html",
            error_code=404,
            error_message="The requested page could not be found."
        ), 404

    @app.errorhandler(500)
    def server_error(error):
        db.session.rollback()

        return render_template(
            "error.html",
            error_code=500,
            error_message="An unexpected server error occurred."
        ), 500

    return app


if __name__ == "__main__":

    app = create_app()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
