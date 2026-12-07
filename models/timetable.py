
from database.db_connection import db


class Timetable(db.Model):
    __tablename__ = "timetable"

    timetable_id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    course_name = db.Column(db.String(100), nullable=False)
    subject = db.Column(db.String(100), nullable=False)
    room_number = db.Column(db.String(30))

    class_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)

    __table_args__ = (
        db.CheckConstraint(
            "end_time > start_time",
            name="chk_timetable_time"
        ),
    )

    def __repr__(self):
        return f"<Timetable {self.subject}>"
