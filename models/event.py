
from database.db_connection import db


class CampusEvent(db.Model):
    __tablename__ = "campus_events"

    event_id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    event_name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    event_date = db.Column(db.Date, nullable=False)
    location = db.Column(db.String(100))

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

    def __repr__(self):
        return f"<CampusEvent {self.event_name}>"
