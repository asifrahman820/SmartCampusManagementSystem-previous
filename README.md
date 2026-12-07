# Smart Campus Management System

A Flask and MySQL application for student and staff accounts, attendance, timetables, room bookings, events and complaints.

## Setup

1. Create and activate a Python virtual environment.
2. Install the dependencies with `python -m pip install -r requirements.txt`.
3. Run `database/database.sql` in MySQL to create the database and tables.
4. Create a local `.env` file with `SECRET_KEY`, `DB_USER` and `DB_PASSWORD`. Generate a Flask secret with `python -c "import secrets; print(secrets.token_hex(32))"`. The defaults for `DB_HOST` and `DB_NAME` are `localhost` and `smart_campus_db`.
5. From the project root, run `python -m database.seed_admin` and enter a password for the starter staff account when prompted.
6. Start the local app with `python app.py` and open `http://127.0.0.1:5000`.

Run the automated tests with `python -m pytest -q`.

## Git workflow

`main` holds the integrated project. Asif works from `asif` and Parvez works from `parvez`. Open a pull request into `main` when a change is ready. Asif coordinates review and merging as team lead.
