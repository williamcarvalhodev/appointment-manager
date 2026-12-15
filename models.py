from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Service(db.Model):
    __tablename__ = "services"

    id = db.mapped_column(db.Integer, primary_key=True)
    name = db.mapped_column(db.String(100), nullable=False)
    description = db.mapped_column(db.Text, nullable=True)
    duration = db.mapped_column(db.Integer, nullable=False)
    price = db.mapped_column(db.Numeric(8, 2), nullable=False)

    # One service can have many appointments
    appointments = db.relationship(
        "Appointment",
        back_populates="service"
    )

    def __repr__(self):
        return f"<Service {self.name}>"


class Appointment(db.Model):
    __tablename__ = "appointments"

    id = db.mapped_column(db.Integer, primary_key=True)
    client_name = db.mapped_column(db.String(100), nullable=False)
    client_email = db.mapped_column(db.String(150), nullable=False)
    date = db.mapped_column(db.Date, nullable=False)
    time = db.mapped_column(db.String(5), nullable=False)
    status = db.mapped_column(db.String(20), default="Pending")
    notes = db.mapped_column(db.Text, nullable=True)

    service_id = db.mapped_column(
        db.Integer,
        db.ForeignKey("services.id"),
        nullable=False
    )

    # Each appointment belongs to one service
    service = db.relationship(
        "Service",
        back_populates="appointments"
    )

    def __repr__(self):
        return f"<Appointment {self.id}>"