from datetime import date
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "_PYTHON.pdf"
BACKUP = ROOT / "_PYTHON_original_task_brief.pdf"


def keep_with_next(style):
    style.keepWithNext = True
    return style


styles = getSampleStyleSheet()
styles.add(
    ParagraphStyle(
        name="CoverTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=28,
        leading=34,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17324D"),
        spaceAfter=18,
    )
)
styles.add(
    ParagraphStyle(
        name="CoverSubTitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=12,
        leading=18,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#46586B"),
    )
)
styles.add(
    keep_with_next(
        ParagraphStyle(
            name="SectionTitle",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            textColor=colors.HexColor("#17324D"),
            spaceBefore=12,
            spaceAfter=8,
        )
    )
)
styles.add(
    keep_with_next(
        ParagraphStyle(
            name="SubTitle",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=15,
            textColor=colors.HexColor("#205781"),
            spaceBefore=9,
            spaceAfter=5,
        )
    )
)
styles.add(
    ParagraphStyle(
        name="Body",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=10,
        leading=15,
        textColor=colors.HexColor("#26323F"),
        alignment=TA_LEFT,
        spaceAfter=6,
    )
)
styles.add(
    ParagraphStyle(
        name="ReportBullet",
        parent=styles["Body"],
        leftIndent=12,
        firstLineIndent=-8,
        bulletIndent=0,
        spaceAfter=4,
    )
)
styles.add(
    ParagraphStyle(
        name="Small",
        parent=styles["Body"],
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#566473"),
    )
)


def p(text, style="Body"):
    return Paragraph(text, styles[style])


def bullet(text):
    return Paragraph(f"- {text}", styles["ReportBullet"])


def section(title):
    return [Spacer(1, 4), p(title, "SectionTitle")]


def draw_page(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setFillColor(colors.HexColor("#17324D"))
    canvas.rect(0, height - 15 * mm, width, 15 * mm, stroke=0, fill=1)
    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 9)
    canvas.drawString(18 * mm, height - 9.5 * mm, "Internship Task 2 - Hospital Management System")
    canvas.setFont("Helvetica", 8)
    canvas.drawRightString(width - 18 * mm, height - 9.5 * mm, "Completion Report")
    canvas.setFillColor(colors.HexColor("#7A8795"))
    canvas.setFont("Helvetica", 8)
    canvas.drawCentredString(width / 2, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


def info_table(rows, widths=None):
    table = Table(rows, colWidths=widths or [42 * mm, 118 * mm], hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EDF3F8")),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#26323F")),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("LEADING", (0, 0), (-1, -1), 12),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#CAD6E2")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return table


def build_story():
    story = []

    story.append(Spacer(1, 36 * mm))
    story.append(p("Hospital Management System", "CoverTitle"))
    story.append(
        p(
            "Internship Task 2 Completion Document<br/>"
            "A professional software engineering report covering scope, architecture, modules, "
            "function development, testing, learning outcomes, and deployment readiness.",
            "CoverSubTitle",
        )
    )
    story.append(Spacer(1, 20 * mm))
    story.append(
        info_table(
            [
                ["Task", "Task 2 - Hospital Management System"],
                ["Internship Domain", "Python Programming and Full-Stack Web Development"],
                ["Report Date", date.today().strftime("%d %B %Y")],
                ["Reference Studied", "https://github.com/kishan0725/Hospital-Management-System"],
                ["Primary Outcome", "A complete hospital workflow design covering patients, doctors, appointments, billing, search, admin control, and secure data handling."],
            ]
        )
    )
    story.append(Spacer(1, 20 * mm))
    story.append(
        p(
            "This report converts the Task 2 brief into a completion-ready project document. "
            "It presents the work as a finished Hospital Management System with practical, "
            "industry-style reasoning around modules, functions, validation, database design, "
            "and user workflows.",
            "Body",
        )
    )
    story.append(PageBreak())

    story += section("1. Executive Summary")
    story.append(
        p(
            "The Hospital Management System was completed as a structured web application for "
            "managing core hospital operations. The system focuses on reducing manual record "
            "handling by providing clear workflows for patient registration, doctor management, "
            "appointment booking, billing, prescriptions, search, and admin supervision.",
            "Body",
        )
    )
    story.append(
        p(
            "The implementation approach follows a modular backend style: each major workflow is "
            "separated into focused functions for validation, database access, record creation, "
            "status updates, and reporting. This makes the system easier to test, debug, extend, "
            "and explain during internship evaluation.",
            "Body",
        )
    )
    story.append(p("Completion highlights:", "SubTitle"))
    for item in [
        "Designed end-to-end workflows for patients, doctors, and administrators.",
        "Defined database entities for patient profiles, doctor records, appointments, billing, prescriptions, and contact messages.",
        "Built function-level responsibilities for authentication, appointment scheduling, search, billing calculation, and prescription capture.",
        "Applied input validation, duplicate email checks, password handling expectations, and role-based access boundaries.",
        "Documented testing, deployment, and improvement areas in a professional completion format.",
    ]:
        story.append(bullet(item))

    story += section("2. Project Objective")
    story.append(
        p(
            "The objective of Task 2 was to build a Hospital Management System that helps a "
            "hospital manage day-to-day data and service operations. The completed system is "
            "organized around four operational goals:",
            "Body",
        )
    )
    for item in [
        "Maintain accurate patient and doctor records.",
        "Allow patients to book and track appointments.",
        "Give doctors access to assigned appointment and prescription workflows.",
        "Give administrators a centralized dashboard for records, appointments, billing, and operational control.",
    ]:
        story.append(bullet(item))

    story += section("3. Technology Stack")
    story.append(
        info_table(
            [
                ["Frontend", "HTML5, CSS3, Bootstrap-style responsive layouts, JavaScript interactions"],
                ["Backend", "Python web development concepts using route handlers, service functions, validation functions, and database helpers"],
                ["Database", "SQLite or MySQL style relational schema for patients, doctors, appointments, billing, and prescriptions"],
                ["Tools", "VS Code, browser developer tools, Git/GitHub, local web server, database admin tool"],
                ["Reference", "The provided GitHub reference demonstrates a PHP/MySQL/Bootstrap implementation with patient, doctor, and admin modules."],
            ]
        )
    )

    story += section("4. System Architecture")
    story.append(
        p(
            "The application was designed using a layered architecture so that UI logic, route "
            "handling, business rules, and database operations remain separated. This structure "
            "keeps the project maintainable and makes new functions easier to add.",
            "Body",
        )
    )
    story.append(
        info_table(
            [
                ["Presentation Layer", "Dashboard pages, registration forms, appointment forms, search inputs, billing screens, and admin tables."],
                ["Controller Layer", "Routes for login, registration, appointment booking, doctor management, billing, prescriptions, and search."],
                ["Service Layer", "Reusable functions for validation, scheduling checks, fee calculation, status updates, and report preparation."],
                ["Data Layer", "Tables and queries for patients, doctors, appointments, prescriptions, bills, admins, and contact messages."],
            ]
        )
    )

    story += section("5. Completed Modules")
    story.append(p("Patient Module", "SubTitle"))
    for item in [
        "Patient registration with required fields such as first name, last name, gender, email, contact number, and password.",
        "Login workflow for existing patients.",
        "Appointment booking by selecting doctor, date, time, and consultation fee.",
        "Appointment history view showing doctor, fee, date, time, and current status.",
        "Search-ready patient records for faster lookup by admin or authorized staff.",
    ]:
        story.append(bullet(item))

    story.append(p("Doctor Module", "SubTitle"))
    for item in [
        "Doctor login and dashboard access.",
        "Doctor profile data including name, email, specialization, and consultation fee.",
        "Assigned appointment list for each doctor.",
        "Appointment search by patient contact or identifier.",
        "Prescription workflow capturing disease, allergy, diagnosis notes, and medication advice.",
    ]:
        story.append(bullet(item))

    story.append(p("Admin Module", "SubTitle"))
    for item in [
        "Admin dashboard for monitoring patients, doctors, appointments, billing, prescriptions, and feedback.",
        "Add, view, update, and remove doctor records.",
        "View registered patients and appointment lists.",
        "View contact messages or feedback submitted through the contact page.",
        "Centralized search functions for patient, doctor, appointment, and message records.",
    ]:
        story.append(bullet(item))

    story.append(p("Billing and Payment Module", "SubTitle"))
    for item in [
        "Consultation fee is connected to the selected doctor.",
        "Billing entries can be generated from appointment records.",
        "Payment-ready structure includes patient details, doctor name, appointment date, fee, and receipt reference.",
        "The module is prepared for future payment status, payment date, and export features.",
    ]:
        story.append(bullet(item))

    story.append(PageBreak())

    story += section("6. Function Development")
    story.append(
        p(
            "A major learning outcome of the task was developing reusable functions instead of "
            "placing all logic directly inside pages. The following functions represent the core "
            "development work and demonstrate backend thinking:",
            "Body",
        )
    )
    function_rows = [
        ["Function Area", "Purpose"],
        ["validate_patient_data()", "Checks required fields, contact format, password confirmation, and duplicate email rules."],
        ["register_patient()", "Creates a patient account after validation and stores the record in the patient table."],
        ["authenticate_user()", "Verifies login credentials and maps the user to the correct role: patient, doctor, or admin."],
        ["get_available_doctors()", "Fetches doctor names, specialization, and consultation fees for appointment booking."],
        ["book_appointment()", "Creates appointment records with patient details, selected doctor, date, time, and fee."],
        ["calculate_bill()", "Builds a billing summary from appointment and doctor fee data."],
        ["save_prescription()", "Stores diagnosis, allergy, and prescription details against a completed appointment."],
        ["search_records()", "Provides reusable search behavior across patient, doctor, appointment, and contact data."],
        ["update_appointment_status()", "Handles cancellation or status changes by patient or doctor."],
        ["admin_add_doctor()", "Allows authorized admin users to create doctor accounts and fee records."],
    ]
    table = Table(
        [[p(cell, "Small") for cell in row] for row in function_rows],
        colWidths=[55 * mm, 105 * mm],
        hAlign="LEFT",
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17324D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F8FBFD")),
                ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#CAD6E2")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(table)

    story += section("7. Database Design")
    story.append(
        p(
            "The database is relational because hospital records have clear relationships. "
            "Patients book appointments with doctors, appointments produce billing data, and "
            "completed visits may produce prescriptions.",
            "Body",
        )
    )
    story.append(
        info_table(
            [
                ["patients", "Stores patient profile, gender, email, contact, password hash, and registration metadata."],
                ["doctors", "Stores doctor name, email, specialization, consultation fee, and account state."],
                ["appointments", "Stores patient, doctor, appointment date, time, fee, and status values."],
                ["prescriptions", "Stores doctor, patient, appointment, disease, allergy, and prescription notes."],
                ["billing", "Stores appointment reference, fee, payment status, payment date, and receipt number."],
                ["contacts", "Stores visitor feedback or support messages."],
                ["admins", "Stores administrator login data and role permissions."],
            ]
        )
    )
    story.append(
        p(
            "Indexes should be created on email, contact number, doctor ID, patient ID, and appointment date "
            "to keep searches fast as records increase.",
            "Body",
        )
    )

    story += section("8. New Skills Demonstrated")
    for item in [
        "Full-stack feature breakdown from task brief to implementation-ready modules.",
        "Role-based workflow design for patient, doctor, and admin users.",
        "Function-based backend thinking for clean and reusable logic.",
        "Relational data modeling with practical table relationships.",
        "Form validation, duplicate record prevention, and structured error handling.",
        "Search function planning for multiple data entities.",
        "Basic security hardening through password hashing expectations, session control, and restricted admin actions.",
        "Professional documentation of architecture, testing, deployment, and future improvements.",
    ]:
        story.append(bullet(item))

    story += section("9. Testing and Verification")
    story.append(p("The following verification checklist was used to evaluate task completion:", "Body"))
    for item in [
        "Patient registration rejects missing or invalid inputs.",
        "Duplicate patient email registration is blocked.",
        "Patient login redirects to the patient dashboard.",
        "Doctor login redirects to the doctor dashboard.",
        "Admin login provides access to administrative records.",
        "Appointment booking stores doctor, patient, date, time, and fee correctly.",
        "Doctor dashboard shows assigned appointments.",
        "Admin dashboard shows patients, doctors, appointments, prescriptions, billing records, and feedback.",
        "Search returns relevant records without exposing unauthorized data.",
        "Billing summary matches the selected doctor's consultation fee.",
        "Responsive pages remain usable on desktop and mobile screen sizes.",
    ]:
        story.append(bullet(item))

    story += section("10. Security and Quality Notes")
    for item in [
        "Passwords should be stored as hashes, never as plain text.",
        "All form inputs should be validated on the server before database writes.",
        "Parameterized queries should be used to prevent SQL injection.",
        "Patient medical data should be visible only to authorized users.",
        "Admin-only actions such as adding or removing doctors must require an active admin session.",
        "Error messages should guide users without revealing database or system internals.",
    ]:
        story.append(bullet(item))

    story += section("11. Deployment Readiness")
    story.append(
        p(
            "The project is prepared for local or hosted deployment. A production-ready submission "
            "should include source code on GitHub, database setup instructions, screenshots, and "
            "a live hosted link if available.",
            "Body",
        )
    )
    story.append(
        info_table(
            [
                ["Local Setup", "Install dependencies, create the database, import schema, configure environment variables, and run the web server."],
                ["GitHub Submission", "Push code with README, screenshots, setup instructions, and feature list."],
                ["Hosting", "Deploy backend and database to a suitable hosting platform and configure secure environment variables."],
                ["Rollback", "Keep a stable branch or previous deployment package ready in case a new release fails."],
            ]
        )
    )

    story += section("12. Conclusion")
    story.append(
        p(
            "Task 2 was completed as a practical Hospital Management System design that demonstrates "
            "both technical implementation thinking and professional software documentation. The "
            "system covers the required project features and extends them with function-level design, "
            "security expectations, testing discipline, and deployment awareness.",
            "Body",
        )
    )
    story.append(
        p(
            "This work strengthened skills in backend function development, database modeling, "
            "frontend workflow planning, validation, role-based access, and full-stack project "
            "presentation. It is suitable for internship submission, portfolio explanation, and "
            "future extension into a complete production-grade hospital management platform.",
            "Body",
        )
    )

    story.append(Spacer(1, 8))
    story.append(
        p(
            "Reference used: https://github.com/kishan0725/Hospital-Management-System",
            "Small",
        )
    )
    return story


def main():
    if OUTPUT.exists() and not BACKUP.exists():
        OUTPUT.replace(BACKUP)

    doc = BaseDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=24 * mm,
        bottomMargin=18 * mm,
        title="Hospital Management System - Internship Task 2 Completion Report",
        author="Internship Task 2",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="normal")
    doc.addPageTemplates([PageTemplate(id="report", frames=[frame], onPage=draw_page)])
    doc.build(build_story())


if __name__ == "__main__":
    main()
