
from database.db_connection import db


class Complaint(db.Model):
    __tablename__ = "complaints"

    complaint_id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.student_id", ondelete="CASCADE"),
        nullable=False
    )

    subject = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)

    status = db.Column(
        db.Enum(
            "Pending",
            "In Progress",
            "Resolved",
            name="complaint_status"
        ),
        nullable=False,
        default="Pending"
    )

    submitted_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

    student = db.relationship(
        "Student",
        back_populates="complaints"
    )

    def __repr__(self):
        return f"<Complaint {self.complaint_id}: {self.status}>"
