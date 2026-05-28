# Hospital Management System 🏥

A highly-polished, secure, and production-ready Python & Flask web application designed to streamline core healthcare operations. It supports fully integrated role-based workflows for Patients, Doctors, and Administrators, backed by a relational SQLite database.

## 🚀 Live Demo
Experience the system live in your browser:
👉 **[https://hospital-management-system-v83q.onrender.com/](https://hospital-management-system-v83q.onrender.com/)**

---

## 📝 Project Description
This project represents a modern, developer-grade implementation of the **Hospital Management System** (Internship Task 2). It features an elegant light tech aesthetic using custom glassmorphic panels, rich shadows, fluid grids, and beautiful typography (`Outfit` and `Plus Jakarta Sans`). 

The application removes typical data-entry friction by featuring **zero-authentication direct URL access**—meaning anybody can access the dashboard interfaces directly or test out workflows instantly without the need to enter manual passwords.

### 🌟 Key Features
- **Patient Dashboard**: Dynamic appointment booking, diagnostic prescription histories, and instant bill payment processing.
- **Doctor Dashboard**: Assigned appointment search filters, status logs, and dynamic prescription advice submission.
- **Admin Control Center**: Full doctor profile management (add, edit, view), global search across patients and appointments, and real-time support message intake logs.
- **Automated Billing System**: Invoices are dynamically generated upon appointment bookings and mapped directly to the active consultation fee of the selected doctor.
- **Responsive Web Design**: Mobile-friendly navigation bars, adaptive forms, and custom table row cards that adapt flawlessly to all screen sizes.

---

## 🔑 Demo Accounts & Zero-Auth Bypass Links

### ⚡ Direct Instant-Access Links
You can bypass the login form entirely and jump straight into any dashboard by opening these direct URLs:
* **Admin Dashboard**: [https://hospital-management-system-v83q.onrender.com/admin](https://hospital-management-system-v83q.onrender.com/admin)
* **Doctor Dashboard**: [https://hospital-management-system-v83q.onrender.com/doctor](https://hospital-management-system-v83q.onrender.com/doctor)
* **Patient Dashboard**: [https://hospital-management-system-v83q.onrender.com/patient](https://hospital-management-system-v83q.onrender.com/patient)

### 👤 Standard Credentials Table
If you prefer to log in manually via the [Sign In Page](https://hospital-management-system-v83q.onrender.com/login):

| Role | Name | Email | Password | Specialty / Fee |
| :--- | :--- | :--- | :--- | :--- |
| **Admin** | Admin Desk | `admin@hms.local` | `admin123` | Control Panel |
| **Doctor** | Dr. Dharmender Chauhan | `dharmender@hms.local` | `doctor123` | Cardiology (₹1000) |
| **Doctor** | Dr. Rishita Sorout | `rishita@hms.local` | `doctor123` | Neurology (₹1500) |
| **Doctor** | Dr. Aarti Jakhad | `aarti@hms.local` | `doctor123` | General Medicine (₹670) |
| **Patient** | Demo Patient | `patient@example.com` | `patient123` | Auto-Seeded |

---

## 🛠️ Run Locally

### 1. Start the Server
```powershell
python app.py
```

### 2. Access the Application
Open your browser and navigate to:
```text
http://127.0.0.1:5000
```
*The SQLite database (`hospital.db`) is automatically initialized and seeded on your first run.*

---

## 🧪 Run Tests
To run the automated integration test suite:
```powershell
python -m unittest discover -s tests
```

---

## 📂 Project Structure
```text
├── app.py                     # Main Flask application & database schema
├── requirements.txt           # Project dependencies & Gunicorn WSGI
├── static/
│   └── styles.css             # Premium glassmorphic styling stylesheet
├── templates/
│   ├── base.html              # Core layout structure with Google Fonts
│   ├── index.html             # Homepage, dynamic metrics, and contact form
│   ├── login.html             # Clean modern login form
│   ├── register.html          # Patient registration form
│   ├── admin_dashboard.html   # Control panel for doctor list & search
│   ├── doctor_dashboard.html  # Assigned appointments & prescriptions
│   └── patient_dashboard.html # Appointment booking & billing history
└── tests/
    └── test_app.py            # Integration test cases for all user roles
```
