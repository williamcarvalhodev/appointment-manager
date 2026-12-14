from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Service(db.Model):
    __tablename__ = "services"

    id = db.mapped_column(db.Integer, primary_key=True)
    name = db.mapped_column(db.String(100), nullable=False)
    description = db.mapped_column(db.Text, nullable=True)
    duration = db.mapped_column(db.Integer, nullable=False)
    price = db.mapped_column(db.Numeric(8, 2), nullable=False)

    def __repr__(self):
        return f"<Service {self.name}>"