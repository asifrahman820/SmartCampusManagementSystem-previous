
from database.db_connection import db


class Booking(db.Model):
    __tablename__ = "bookings"

    booking_id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.student_id", ondelete="CASCADE"),
        nullable=False
    )

    room_number = db.Column(db.String(30), nullable=False)
    booking_date = db.Column(db.Date, nullable=False)

    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)

    status = db.Column(
        db.Enum(
            "Pending",
            "Approved",
            "Rejected",
            name="booking_status"
        ),
        nullable=False,
        default="Pending"
    )

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

    student = db.relationship(
        "Student",
        back_populates="bookings"
    )

    __table_args__ = (
        db.CheckConstraint(
            "end_time > start_time",
            name="chk_booking_time"
        ),
        db.Index("idx_booking_date", "booking_date"),
        db.Index("idx_booking_room", "room_number"),
    )

    def __repr__(self):
        return f"<Booking {self.booking_id}: {self.status}>"
