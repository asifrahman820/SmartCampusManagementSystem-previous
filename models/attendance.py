
from database.db_connection import db


class Attendance(db.Model):
    __tablename__ = "attendance"

    attendance_id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.student_id", ondelete="CASCADE"),
        nullable=False
    )

    attendance_date = db.Column(db.Date, nullable=False)

    status = db.Column(
        db.Enum("Present", "Absent", "Late", name="attendance_status"),
        nullable=False
    )

    student = db.relationship(
        "Student",
        back_populates="attendance_records"
    )

    __table_args__ = (
        db.UniqueConstraint(
            "student_id",
            "attendance_date",
            name="unique_student_attendance"
        ),
    )

    def __repr__(self):
        return f"<Attendance {self.student_id}: {self.status}>"
