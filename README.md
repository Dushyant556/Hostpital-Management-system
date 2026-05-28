# Hospital Management System

Internship Task 2 implementation using Python, Flask, SQLite, HTML, CSS, and server-rendered templates.

## Features

- Patient registration and login
- Doctor and admin login
- Patient appointment booking
- Doctor appointment search
- Prescription creation and updates
- Automatic billing after appointment booking
- Patient and admin bill payment status updates
- Admin doctor management
- Admin search across users and appointments
- Contact messages for hospital desk follow-up
- Responsive dashboard UI

## Demo Accounts

| Role | Email | Password |
| --- | --- | --- |
| Admin | `admin@hms.local` | `admin123` |
| Doctor | `dharmender@hms.local` | `doctor123` |
| Doctor | `rishita@hms.local` | `doctor123` |
| Doctor | `aarti@hms.local` | `doctor123` |

## Run Locally

```powershell
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

The SQLite database is created automatically as `hospital.db` on first run.

## Run Tests

```powershell
python -m unittest discover -s tests
```

## Project Structure

```text
app.py
templates/
static/
tests/
requirements.txt
_PYTHON.pdf
```

## Internship Submission Notes

The generated `_PYTHON.pdf` documents the Task 2 completion, architecture, function development, testing approach, and learning outcomes. The original assignment brief is preserved as `_PYTHON_original_task_brief.pdf`.
