from flask import Flask, render_template, request, redirect, url_for
from decimal import Decimal, InvalidOperation
from models import db, Service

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
    services = db.session.execute(
        db.select(Service).order_by(Service.name)
    ).scalars().all()

    return render_template("services.html", services=services)


@app.route("/services/add", methods=["GET", "POST"])
def add_service():
    """Create a new service and save it to the database."""

    if request.method == "POST":
        name = request.form["name"].strip()
        description = request.form["description"].strip()

        try:
            duration = int(request.form["duration"])
            price = Decimal(request.form["price"])

            if not name or len(name) > 100:
                raise ValueError

            if duration <= 0 or not price.is_finite():
                raise ValueError

            if price < 0 or price > Decimal("999999.99"):
                raise ValueError

        except (ValueError, InvalidOperation):
            return render_template(
                "add_service.html",
                error="Please enter valid service details."
            )

        # Check if the service name already exists
        existing_service = db.session.execute(
            db.select(Service).where(
                db.func.lower(Service.name) == name.lower()
            )
        ).scalars().first()

        if existing_service:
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
    """Update an existing service in the database."""

    service = db.get_or_404(Service, service_id)

    if request.method == "POST":
        name = request.form["name"].strip()
        description = request.form["description"].strip()

        try:
            duration = int(request.form["duration"])
            price = Decimal(request.form["price"])

            if not name or len(name) > 100:
                raise ValueError

            if duration <= 0 or not price.is_finite():
                raise ValueError

            if price < 0 or price > Decimal("999999.99"):
                raise ValueError

        except (ValueError, InvalidOperation):
            return render_template(
                "edit_service.html",
                service=service,
                error="Please enter valid service details."
            )

        # Check for duplicates, excluding the current service
        existing_service = db.session.execute(
            db.select(Service).where(
                db.func.lower(Service.name) == name.lower(),
                Service.id != service_id
            )
        ).scalars().first()

        if existing_service:
            return render_template(
                "edit_service.html",
                service=service,
                error="A service with this name already exists."
            )

        # Update the existing service
        service.name = name
        service.description = description
        service.duration = duration
        service.price = price

        db.session.commit()

        return redirect(url_for("services"))

    return render_template("edit_service.html", service=service)

@app.route("/services/delete/<int:service_id>", methods=["POST"])
def delete_service(service_id):
    """Delete an existing service from the database."""

    service = db.get_or_404(Service, service_id)

    db.session.delete(service)
    db.session.commit()

    return redirect(url_for("services"))

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")