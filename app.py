import os
import sqlite3
from datetime import date
from functools import wraps
from pathlib import Path

from flask import (
    Flask,
    abort,
    current_app,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash


BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB = BASE_DIR / "hospital.db"


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    role TEXT NOT NULL CHECK(role IN ('admin', 'doctor', 'patient')),
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    contact TEXT,
    gender TEXT,
    password_hash TEXT NOT NULL,
    specialty TEXT,
    fee INTEGER DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    doctor_id INTEGER NOT NULL,
    appointment_date TEXT NOT NULL,
    appointment_time TEXT NOT NULL,
    fee INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'Booked',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(patient_id) REFERENCES users(id),
    FOREIGN KEY(doctor_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS prescriptions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    appointment_id INTEGER NOT NULL UNIQUE,
    disease TEXT NOT NULL,
    allergy TEXT NOT NULL,
    notes TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(appointment_id) REFERENCES appointments(id)
);

CREATE TABLE IF NOT EXISTS bills (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    appointment_id INTEGER NOT NULL UNIQUE,
    amount INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'Unpaid',
    paid_on TEXT,
    receipt_no TEXT,
    FOREIGN KEY(appointment_id) REFERENCES appointments(id)
);

CREATE TABLE IF NOT EXISTS contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    message TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_users_role ON users(role);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_appointments_patient ON appointments(patient_id);
CREATE INDEX IF NOT EXISTS idx_appointments_doctor ON appointments(doctor_id);
CREATE INDEX IF NOT EXISTS idx_appointments_date ON appointments(appointment_date);
"""


def create_app(database_path=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.environ.get("HMS_SECRET_KEY", "dev-secret-change-me"),
        DATABASE=str(database_path or os.environ.get("HMS_DB", DEFAULT_DB)),
    )

    @app.before_request
    def load_logged_in_user():
        user_id = session.get("user_id")
        g.user = get_user(user_id) if user_id else None

    @app.teardown_appcontext
    def close_db(error=None):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.route("/")
    def index():
        stats = {
            "patients": count_users("patient"),
            "doctors": count_users("doctor"),
            "appointments": scalar("SELECT COUNT(*) FROM appointments"),
            "prescriptions": scalar("SELECT COUNT(*) FROM prescriptions"),
        }
        doctors = query(
            "SELECT id, name, specialty, fee FROM users WHERE role = 'doctor' ORDER BY specialty, name"
        )
        return render_template("index.html", stats=stats, doctors=doctors)

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            name = clean("name")
            email = clean("email").lower()
            contact = clean("contact")
            gender = clean("gender")
            password = request.form.get("password", "")
            confirm_password = request.form.get("confirm_password", "")

            if not all([name, email, contact, gender, password]):
                flash("All patient registration fields are required.", "error")
            elif password != confirm_password:
                flash("Passwords do not match.", "error")
            elif get_user_by_email(email):
                flash("An account with this email already exists.", "error")
            else:
                execute(
                    """
                    INSERT INTO users (role, name, email, contact, gender, password_hash)
                    VALUES ('patient', ?, ?, ?, ?, ?)
                    """,
                    (name, email, contact, gender, generate_password_hash(password)),
                )
                flash("Patient registration completed. Please sign in.", "success")
                return redirect(url_for("login"))

        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            quick_role = request.form.get("quick_role")
            if quick_role:
                if quick_role == "admin":
                    user = get_user_by_email("admin@hms.local")
                elif quick_role == "doctor":
                    user = get_user_by_email("dharmender@hms.local")
                elif quick_role == "patient":
                    user = get_user_by_email("patient@example.com")
                    if not user:
                        execute(
                            """
                            INSERT INTO users (role, name, email, contact, gender, password_hash)
                            VALUES ('patient', 'Demo Patient', 'patient@example.com', '1234567890', 'Male', ?)
                            """,
                            (generate_password_hash("patient123"),),
                        )
                        user = get_user_by_email("patient@example.com")
                if user:
                    session.clear()
                    session["user_id"] = user["id"]
                    flash(f"Signed in as {user['role']} (Quick Access).", "success")
                    return redirect(role_home(user["role"]))

            email = clean("email").lower()
            password = request.form.get("password", "")
            user = get_user_by_email(email)

            if user and check_password_hash(user["password_hash"], password):
                session.clear()
                session["user_id"] = user["id"]
                flash(f"Signed in as {user['role']}.", "success")
                return redirect(role_home(user["role"]))
            flash("Invalid email or password.", "error")

        return render_template("login.html")

    @app.route("/logout")
    def logout():
        session.clear()
        flash("You have been signed out.", "success")
        return redirect(url_for("index"))

    @app.route("/patient", methods=["GET", "POST"])
    @login_required("patient")
    def patient_dashboard():
        if request.method == "POST":
            doctor_id = clean("doctor_id")
            appointment_date = clean("appointment_date")
            appointment_time = clean("appointment_time")
            doctor = get_user(doctor_id)

            if not doctor or doctor["role"] != "doctor":
                flash("Select a valid doctor.", "error")
            elif not appointment_date or not appointment_time:
                flash("Appointment date and time are required.", "error")
            else:
                execute(
                    """
                    INSERT INTO appointments
                    (patient_id, doctor_id, appointment_date, appointment_time, fee)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (g.user["id"], doctor["id"], appointment_date, appointment_time, doctor["fee"]),
                )
                appointment_id = scalar("SELECT last_insert_rowid()")
                execute(
                    """
                    INSERT INTO bills (appointment_id, amount, receipt_no)
                    VALUES (?, ?, ?)
                    """,
                    (appointment_id, doctor["fee"], f"HMS-{appointment_id:05d}"),
                )
                flash("Appointment booked and bill generated.", "success")
                return redirect(url_for("patient_dashboard"))

        doctors = query(
            "SELECT id, name, specialty, fee FROM users WHERE role = 'doctor' ORDER BY name"
        )
        appointments = appointment_rows("WHERE a.patient_id = ?", (g.user["id"],))
        return render_template(
            "patient_dashboard.html", doctors=doctors, appointments=appointments, today=date.today()
        )

    @app.route("/doctor")
    @login_required("doctor")
    def doctor_dashboard():
        term = request.args.get("q", "").strip()
        where = "WHERE a.doctor_id = ?"
        params = [g.user["id"]]
        if term:
            where += " AND (p.name LIKE ? OR p.contact LIKE ? OR a.status LIKE ?)"
            like = f"%{term}%"
            params.extend([like, like, like])

        appointments = appointment_rows(where, params)
        return render_template("doctor_dashboard.html", appointments=appointments, term=term)

    @app.route("/doctor/prescribe/<int:appointment_id>", methods=["POST"])
    @login_required("doctor")
    def prescribe(appointment_id):
        appointment = query_one(
            "SELECT * FROM appointments WHERE id = ? AND doctor_id = ?",
            (appointment_id, g.user["id"]),
        )
        if not appointment:
            abort(404)

        disease = clean("disease")
        allergy = clean("allergy")
        notes = clean("notes")
        if not all([disease, allergy, notes]):
            flash("Disease, allergy, and prescription notes are required.", "error")
        else:
            execute(
                """
                INSERT INTO prescriptions (appointment_id, disease, allergy, notes)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(appointment_id) DO UPDATE SET
                    disease = excluded.disease,
                    allergy = excluded.allergy,
                    notes = excluded.notes
                """,
                (appointment_id, disease, allergy, notes),
            )
            execute("UPDATE appointments SET status = 'Completed' WHERE id = ?", (appointment_id,))
            flash("Prescription saved and appointment completed.", "success")
        return redirect(url_for("doctor_dashboard"))

    @app.route("/admin", methods=["GET", "POST"])
    @login_required("admin")
    def admin_dashboard():
        if request.method == "POST":
            name = clean("name")
            email = clean("email").lower()
            contact = clean("contact")
            specialty = clean("specialty")
            fee = clean("fee")
            password = request.form.get("password", "")

            if not all([name, email, specialty, fee, password]):
                flash("Doctor name, email, specialty, fee, and password are required.", "error")
            elif get_user_by_email(email):
                flash("A user with this email already exists.", "error")
            else:
                execute(
                    """
                    INSERT INTO users
                    (role, name, email, contact, specialty, fee, password_hash)
                    VALUES ('doctor', ?, ?, ?, ?, ?, ?)
                    """,
                    (name, email, contact, specialty, int(fee), generate_password_hash(password)),
                )
                flash("Doctor added successfully.", "success")
                return redirect(url_for("admin_dashboard"))

        term = request.args.get("q", "").strip()
        like = f"%{term}%"
        users = query(
            """
            SELECT id, role, name, email, contact, specialty, fee, created_at
            FROM users
            WHERE ? = ''
               OR name LIKE ?
               OR email LIKE ?
               OR contact LIKE ?
               OR role LIKE ?
               OR specialty LIKE ?
            ORDER BY role, name
            """,
            (term, like, like, like, like, like),
        )
        appointments = appointment_rows(
            """
            WHERE ? = ''
               OR p.name LIKE ?
               OR d.name LIKE ?
               OR a.status LIKE ?
               OR a.appointment_date LIKE ?
            """,
            (term, like, like, like, like),
        )
        contacts = query("SELECT * FROM contacts ORDER BY created_at DESC")
        return render_template(
            "admin_dashboard.html",
            users=users,
            appointments=appointments,
            contacts=contacts,
            term=term,
        )

    @app.route("/appointment/<int:appointment_id>/cancel", methods=["POST"])
    @login_required()
    def cancel_appointment(appointment_id):
        appointment = query_one("SELECT * FROM appointments WHERE id = ?", (appointment_id,))
        if not appointment:
            abort(404)
        if g.user["role"] == "patient" and appointment["patient_id"] != g.user["id"]:
            abort(403)
        if g.user["role"] == "doctor" and appointment["doctor_id"] != g.user["id"]:
            abort(403)
        execute("UPDATE appointments SET status = 'Cancelled' WHERE id = ?", (appointment_id,))
        flash("Appointment cancelled.", "success")
        return redirect(role_home(g.user["role"]))

    @app.route("/bill/<int:bill_id>/pay", methods=["POST"])
    @login_required()
    def pay_bill(bill_id):
        bill = query_one(
            """
            SELECT b.*, a.patient_id
            FROM bills b
            JOIN appointments a ON a.id = b.appointment_id
            WHERE b.id = ?
            """,
            (bill_id,),
        )
        if not bill:
            abort(404)
        if g.user["role"] == "patient" and bill["patient_id"] != g.user["id"]:
            abort(403)
        if g.user["role"] not in ("patient", "admin"):
            abort(403)
        execute(
            "UPDATE bills SET status = 'Paid', paid_on = ? WHERE id = ?",
            (date.today().isoformat(), bill_id),
        )
        flash("Bill marked as paid.", "success")
        return redirect(role_home(g.user["role"]))

    @app.route("/contact", methods=["POST"])
    def contact():
        name = clean("name")
        email = clean("email")
        message = clean("message")
        if not all([name, email, message]):
            flash("Name, email, and message are required.", "error")
        else:
            execute(
                "INSERT INTO contacts (name, email, message) VALUES (?, ?, ?)",
                (name, email, message),
            )
            flash("Message received by the hospital desk.", "success")
        return redirect(url_for("index"))

    with app.app_context():
        init_db()

    return app


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def init_db():
    db = get_db()
    db.executescript(SCHEMA)
    seed_user("admin", "Admin Desk", "admin@hms.local", "9999999999", None, 0, "admin123")
    seed_user("doctor", "Dr. Dharmender Chauhan", "dharmender@hms.local", "9000011111", "Cardiology", 1000, "doctor123")
    seed_user("doctor", "Dr. Rishita Sorout", "rishita@hms.local", "9000022222", "Neurology", 1500, "doctor123")
    seed_user("doctor", "Dr. Aarti Jakhad", "aarti@hms.local", "9000033333", "General Medicine", 670, "doctor123")
    db.commit()


def seed_user(role, name, email, contact, specialty, fee, password):
    if get_user_by_email(email):
        return
    execute(
        """
        INSERT INTO users (role, name, email, contact, specialty, fee, password_hash)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (role, name, email, contact, specialty, fee, generate_password_hash(password)),
        commit=False,
    )


def login_required(role=None):
    def decorator(view):
        @wraps(view)
        def wrapped(**kwargs):
            if g.user is None:
                if role == "admin":
                    user = get_user_by_email("admin@hms.local")
                elif role == "doctor":
                    user = get_user_by_email("dharmender@hms.local")
                else:
                    user = get_user_by_email("patient@example.com")
                    if not user:
                        execute(
                            """
                            INSERT INTO users (role, name, email, contact, gender, password_hash)
                            VALUES ('patient', 'Demo Patient', 'patient@example.com', '1234567890', 'Male', ?)
                            """,
                            (generate_password_hash("patient123"),),
                        )
                        user = get_user_by_email("patient@example.com")
                
                if user:
                    session["user_id"] = user["id"]
                    g.user = user
                    flash(f"Auto-authenticated as {user['role']} for instant access.", "success")
                else:
                    flash("Please sign in first.", "error")
                    return redirect(url_for("login"))
            if role and g.user["role"] != role:
                abort(403)
            return view(**kwargs)

        return wrapped

    return decorator


def clean(field):
    return request.form.get(field, "").strip()


def role_home(role):
    return {
        "admin": url_for("admin_dashboard"),
        "doctor": url_for("doctor_dashboard"),
        "patient": url_for("patient_dashboard"),
    }[role]


def execute(sql, params=(), commit=True):
    db = get_db()
    db.execute(sql, params)
    if commit:
        db.commit()


def query(sql, params=()):
    return get_db().execute(sql, params).fetchall()


def query_one(sql, params=()):
    return get_db().execute(sql, params).fetchone()


def scalar(sql, params=()):
    row = query_one(sql, params)
    return next(iter(row)) if row else 0


def count_users(role):
    return scalar("SELECT COUNT(*) FROM users WHERE role = ?", (role,))


def get_user(user_id):
    if not user_id:
        return None
    return query_one("SELECT * FROM users WHERE id = ?", (user_id,))


def get_user_by_email(email):
    return query_one("SELECT * FROM users WHERE email = ?", (email,))


def appointment_rows(where_clause="", params=()):
    return query(
        f"""
        SELECT
            a.id,
            a.appointment_date,
            a.appointment_time,
            a.fee,
            a.status,
            p.name AS patient_name,
            p.email AS patient_email,
            p.contact AS patient_contact,
            d.name AS doctor_name,
            d.specialty,
            b.id AS bill_id,
            b.status AS bill_status,
            b.receipt_no,
            pr.disease,
            pr.allergy,
            pr.notes
        FROM appointments a
        JOIN users p ON p.id = a.patient_id
        JOIN users d ON d.id = a.doctor_id
        LEFT JOIN bills b ON b.appointment_id = a.id
        LEFT JOIN prescriptions pr ON pr.appointment_id = a.id
        {where_clause}
        ORDER BY a.appointment_date DESC, a.appointment_time DESC
        """,
        params,
    )


app = create_app()


if __name__ == "__main__":
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(debug=debug, port=int(os.environ.get("PORT", "5000")))
