import tempfile
import unittest
from pathlib import Path

from app import create_app


class HospitalManagementSystemTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        db_path = Path(self.temp_dir.name) / "test_hospital.db"
        self.app = create_app(db_path)
        self.app.config.update(TESTING=True)
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def login(self, email, password):
        return self.client.post(
            "/login",
            data={"email": email, "password": password},
            follow_redirects=True,
        )

    def test_patient_registration_login_and_booking(self):
        response = self.client.post(
            "/register",
            data={
                "name": "Tony Patient",
                "email": "patient@example.com",
                "contact": "9876543210",
                "gender": "Male",
                "password": "patient123",
                "confirm_password": "patient123",
            },
            follow_redirects=True,
        )
        self.assertIn(b"Patient registration completed", response.data)

        response = self.login("patient@example.com", "patient123")
        self.assertIn(b"Appointments and Billing", response.data)

        response = self.client.post(
            "/patient",
            data={
                "doctor_id": "2",
                "appointment_date": "2026-06-01",
                "appointment_time": "10:30",
            },
            follow_redirects=True,
        )
        self.assertIn(b"Appointment booked and bill generated", response.data)
        self.assertIn(b"Dr. Dharmender Chauhan", response.data)
        self.assertIn(b"Unpaid", response.data)

    def test_doctor_can_prescribe_after_patient_books(self):
        self.client.post(
            "/register",
            data={
                "name": "Tony Patient",
                "email": "patient@example.com",
                "contact": "9876543210",
                "gender": "Male",
                "password": "patient123",
                "confirm_password": "patient123",
            },
            follow_redirects=True,
        )
        self.login("patient@example.com", "patient123")
        self.client.post(
            "/patient",
            data={
                "doctor_id": "2",
                "appointment_date": "2026-06-01",
                "appointment_time": "10:30",
            },
            follow_redirects=True,
        )
        self.client.get("/logout", follow_redirects=True)

        self.login("dharmender@hms.local", "doctor123")
        response = self.client.post(
            "/doctor/prescribe/1",
            data={
                "disease": "Fever",
                "allergy": "None",
                "notes": "Paracetamol after food",
            },
            follow_redirects=True,
        )
        self.assertIn(b"Prescription saved", response.data)
        self.assertIn(b"Completed", response.data)

    def test_admin_can_add_doctor_and_search(self):
        response = self.login("admin@hms.local", "admin123")
        self.assertIn(b"Hospital Control Center", response.data)

        response = self.client.post(
            "/admin",
            data={
                "name": "Dr. Priya Rao",
                "email": "priya@hms.local",
                "contact": "9000044444",
                "specialty": "Dermatology",
                "fee": "700",
                "password": "doctor123",
            },
            follow_redirects=True,
        )
        self.assertIn(b"Doctor added successfully", response.data)

        response = self.client.get("/admin?q=Dermatology")
        self.assertIn(b"Dr. Priya Rao", response.data)


if __name__ == "__main__":
    unittest.main()
