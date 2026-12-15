from flask import Flask, render_template, request, redirect, url_for
from models import db, Service, Appointment

app = Flask(__name__)

# Database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///appointments.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Connect SQLAlchemy to Flask
db.init_app(app)

# Create database tables
with app.app_context():
    db.create_all()


@app.route("/")
def index():
    return render_template("index.html")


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
        if not name or len(name) > 100 or duration <= 0 or not 0 <= price <= 999999.99:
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
        if not name or len(name) > 100 or duration <= 0 or not 0 <= price <= 999999.99:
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

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")