from getpass import getpass


from app import create_app
from database.db_connection import db
from models.user import User
from models.staff import Staff


ADMIN_NAME = "Campus Administrator"
ADMIN_EMAIL = "admin@smartcampus.com"
ADMIN_PASSWORD = getpass("Choose an administrator password: ")
if not ADMIN_PASSWORD:
    raise SystemExit("An administrator password is required.")
ADMIN_PHONE = "9876543210"
ADMIN_DEPARTMENT = "Administration"


app = create_app()

with app.app_context():

    try:
        # Find an existing administrator account
        user = db.session.execute(
            db.select(User).where(
                User.email == ADMIN_EMAIL
            )
        ).scalar_one_or_none()

        if user is None:
            user = User(
                full_name=ADMIN_NAME,
                email=ADMIN_EMAIL,
                role="staff"
            )

            user.set_password(ADMIN_PASSWORD)

            db.session.add(user)
            db.session.flush()

        else:
            user.full_name = ADMIN_NAME
            user.role = "staff"
            user.set_password(ADMIN_PASSWORD)

        # Find or create the staff profile
        staff_record = db.session.execute(
            db.select(Staff).where(
                Staff.email == ADMIN_EMAIL
            )
        ).scalar_one_or_none()

        if staff_record is None:
            staff_record = Staff(
                user_id=user.user_id,
                full_name=ADMIN_NAME,
                email=ADMIN_EMAIL,
                phone=ADMIN_PHONE,
                department=ADMIN_DEPARTMENT
            )

            db.session.add(staff_record)

        else:
            staff_record.user_id = user.user_id
            staff_record.full_name = ADMIN_NAME
            staff_record.phone = ADMIN_PHONE
            staff_record.department = ADMIN_DEPARTMENT

        db.session.commit()

        print("Administrator account created successfully.")
        print("Email:", ADMIN_EMAIL)

    except Exception as error:
        db.session.rollback()
        print("Administrator creation failed:", error)
