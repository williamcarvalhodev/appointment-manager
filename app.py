from flask import Flask, render_template, request, redirect, url_for
from models import db, Service, Appointment
from datetime import date, datetime
import os

app = Flask(__name__)

# Database configuration
if app.debug:
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", "sqlite:///appointments.db"
    )
else:
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ["DATABASE_URL"]

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_pre_ping": True
}

# Connect SQLAlchemy to Flask
db.init_app(app)

# Create database tables
with app.app_context():
    db.create_all()


@app.route("/")
def index():
    """Display the dashboard summary."""

    appointments = Appointment.query.order_by(Appointment.id.desc()).all()

    total_appointments = len(appointments)
    confirmed_appointments = 0
    pending_appointments = 0
    cancelled_appointments = 0

    for appointment in appointments:
        if appointment.status == "Confirmed":
            confirmed_appointments += 1

        elif appointment.status == "Pending":
            pending_appointments += 1

        elif appointment.status == "Cancelled":
            cancelled_appointments += 1

    recent_appointments = appointments[:5]

    return render_template(
        "index.html",
        total_appointments=total_appointments,
        confirmed_appointments=confirmed_appointments,
        pending_appointments=pending_appointments,
        cancelled_appointments=cancelled_appointments,
        recent_appointments=recent_appointments
    )


@app.route("/services")
def services():
    """Display all available services."""

    services = Service.query.order_by(Service.name).all()

    return render_template("services.html", services=services)


@app.route("/services/add", methods=["GET", "POST"])
def add_service():
    """Create a new service."""

    if request.method == "POST":

        name = request.form["name"].strip()
        description = request.form["description"].strip()

        try:
            duration = int(request.form["duration"])
            price = float(request.form["price"])

        except ValueError:
            return render_template(
                "add_service.html",
                error="Please enter valid service details."
            )

        # Validate form data
        if not name or len(name) > 100 or not 1 <= duration <= 1440 or not 0 <= price <= 999999.99:
            return render_template(
                "add_service.html",
                error="Please enter valid service details."
            )

        # Check for duplicate service names
        services = Service.query.all()

        for service in services:
            if service.name.lower() == name.lower():
                return render_template(
                    "add_service.html",
                    error="A service with this name already exists."
                )

        # Create a new service
        service = Service(
            name=name,
            description=description,
            duration=duration,
            price=price
        )

        db.session.add(service)
        db.session.commit()

        return redirect(url_for("services"))

    return render_template("add_service.html")


@app.route("/services/edit/<int:service_id>", methods=["GET", "POST"])
def edit_service(service_id):
    """Update an existing service."""

    service = db.get_or_404(Service, service_id)

    if request.method == "POST":

        name = request.form["name"].strip()
        description = request.form["description"].strip()

        try:
            duration = int(request.form["duration"])
            price = float(request.form["price"])

        except ValueError:
            return render_template(
                "edit_service.html",
                service=service,
                error="Please enter valid service details."
            )

        # Validate form data
        if not name or len(name) > 100 or not 1 <= duration <= 1440 or not 0 <= price <= 999999.99:
            return render_template(
                "edit_service.html",
                service=service,
                error="Please enter valid service details."
            )

        # Check for duplicate service names
        services = Service.query.all()

        for existing_service in services:
            if existing_service.id != service_id:
                if existing_service.name.lower() == name.lower():
                    return render_template(
                        "edit_service.html",
                        service=service,
                        error="A service with this name already exists."
                    )

        # Update the service
        service.name = name
        service.description = description
        service.duration = duration
        service.price = price

        db.session.commit()

        return redirect(url_for("services"))

    return render_template("edit_service.html", service=service)


@app.route("/services/delete/<int:service_id>", methods=["POST"])
def delete_service(service_id):
    """Delete a service if it has no associated appointments."""

    service = db.get_or_404(Service, service_id)

    # Prevent deletion of services with appointments
    if service.appointments:
        services = Service.query.order_by(Service.name).all()

        return render_template(
            "services.html",
            services=services,
            error="This service cannot be deleted because it has appointments."
        )

    db.session.delete(service)
    db.session.commit()

    return redirect(url_for("services"))


@app.route("/appointments")
def appointments():
    """Display all registered appointments."""

    appointments = Appointment.query.order_by(Appointment.date).all()

    return render_template(
        "appointments.html",
        appointments=appointments
    )


@app.route("/appointments/add", methods=["GET", "POST"])
def add_appointment():
    """Create a new appointment."""

    services = Service.query.order_by(Service.name).all()

    if request.method == "POST":

        client_name = request.form["client_name"].strip()
        client_email = request.form["client_email"].strip()
        appointment_time = request.form["time"]
        notes = request.form["notes"].strip()

        try:
            service_id = int(request.form["service_id"])

            year, month, day = request.form["date"].split("-")
            appointment_date = date(int(year), int(month), int(day))
            hour, minute = appointment_time.split(":")

            appointment_datetime = datetime(
                int(year),
                int(month),
                int(day),
                int(hour),
                int(minute)
            )

        except ValueError:
            return render_template(
                "add_appointment.html",
                services=services,
                error="Please enter valid appointment details."
            )

        # Validate client details
        if not client_name or not client_email or not appointment_time:
            return render_template(
                "add_appointment.html",
                services=services,
                error="Please complete all required fields."
            )

        # Validate field lengths and time format
        if len(client_name) > 100 or len(client_email) > 150 or appointment_time != appointment_datetime.strftime("%H:%M"):
            return render_template(
                "add_appointment.html",
                services=services,
                error="Please enter valid appointment details."
            )

        # Validate email address
        if client_email.count("@") != 1 or client_email.startswith("@") or client_email.endswith("@") or " " in client_email:
            return render_template(
                "add_appointment.html",
                services=services,
                error="Please enter a valid email address."
            )

        # Prevent appointments in the past
        if appointment_datetime < datetime.now():
            return render_template(
                "add_appointment.html",
                services=services,
                error="Invalid date or time. Please select a future date and time."
            )

        # Check if the selected service exists
        service = Service.query.filter_by(id=service_id).first()

        if not service:
            return render_template(
                "add_appointment.html",
                services=services,
                error="Please select a valid service."
            )

        # Create the appointment
        appointment = Appointment(
            client_name=client_name,
            client_email=client_email,
            date=appointment_date,
            time=appointment_time,
            status="Pending",
            notes=notes,
            service_id=service.id
        )

        db.session.add(appointment)
        db.session.commit()

        return redirect(url_for("appointments"))

    return render_template(
        "add_appointment.html",
        services=services
    )


@app.route("/appointments/edit/<int:appointment_id>", methods=["GET", "POST"])
def edit_appointment(appointment_id):
    """Update an existing appointment."""

    appointment = db.get_or_404(Appointment, appointment_id)
    services = Service.query.order_by(Service.name).all()

    if request.method == "POST":

        client_name = request.form["client_name"].strip()
        client_email = request.form["client_email"].strip()
        appointment_time = request.form["time"]
        status = request.form["status"]
        notes = request.form["notes"].strip()

        try:
            service_id = int(request.form["service_id"])

            year, month, day = request.form["date"].split("-")
            appointment_date = date(int(year), int(month), int(day))
            hour, minute = appointment_time.split(":")

            appointment_datetime = datetime(
                int(year),
                int(month),
                int(day),
                int(hour),
                int(minute)
            )

        except ValueError:
            return render_template(
                "edit_appointment.html",
                appointment=appointment,
                services=services,
                error="Please enter valid appointment details."
            )

        # Validate required fields
        if not client_name or not client_email or not appointment_time:
            return render_template(
                "edit_appointment.html",
                appointment=appointment,
                services=services,
                error="Please complete all required fields."
            )

        # Validate field lengths and time format
        if len(client_name) > 100 or len(client_email) > 150 or appointment_time != appointment_datetime.strftime("%H:%M"):
            return render_template(
                "edit_appointment.html",
                appointment=appointment,
                services=services,
                error="Please enter valid appointment details."
            )

        # Validate email address
        if client_email.count("@") != 1 or client_email.startswith("@") or client_email.endswith("@") or " " in client_email:
            return render_template(
                "edit_appointment.html",
                appointment=appointment,
                services=services,
                error="Please enter a valid email address."
            )

        # Prevent rescheduling appointments to the past
        if appointment_date != appointment.date or appointment_time != appointment.time:
            if appointment_datetime < datetime.now():
                return render_template(
                    "edit_appointment.html",
                    appointment=appointment,
                    services=services,
                    error="Invalid date or time. Please select a future date and time."
                )
                
        # Check if the selected service exists
        service = Service.query.filter_by(id=service_id).first()

        if not service:
            return render_template(
                "edit_appointment.html",
                appointment=appointment,
                services=services,
                error="Please select a valid service."
            )

        # Validate appointment status
        if status not in ["Pending", "Confirmed", "Completed", "Cancelled"]:
            return render_template(
                "edit_appointment.html",
                appointment=appointment,
                services=services,
                error="Please select a valid status."
            )

        # Update the appointment
        appointment.client_name = client_name
        appointment.client_email = client_email
        appointment.date = appointment_date
        appointment.time = appointment_time
        appointment.status = status
        appointment.notes = notes
        appointment.service_id = service.id

        db.session.commit()

        return redirect(url_for("appointments"))

    return render_template(
        "edit_appointment.html",
        appointment=appointment,
        services=services
    )


@app.route("/appointments/delete/<int:appointment_id>", methods=["POST"])
def delete_appointment(appointment_id):
    """Delete pending or cancelled appointments."""

    appointment = db.get_or_404(Appointment, appointment_id)

    # Prevent deletion of confirmed or completed appointments
    if appointment.status not in ["Pending", "Cancelled"]:
        appointments = Appointment.query.order_by(Appointment.date).all()

        return render_template(
            "appointments.html",
            appointments=appointments,
            error="Only pending or cancelled appointments can be deleted."
        )

    db.session.delete(appointment)
    db.session.commit()

    return redirect(url_for("appointments"))

