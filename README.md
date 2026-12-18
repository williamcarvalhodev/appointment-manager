
# Appointment Manager

A simple web application for managing services and client appointments.

## Live Application

https://appointment-manager-6hk0.onrender.com/

The application is hosted on Render using its free plan, so it may take a short time to load after a period of inactivity.

## Features

- Dashboard with appointment statistics.
- Create, view, edit and delete services.
- Create, view, edit and delete appointments.
- Appointment status management.
- Form validation and error messages.
- Protection against duplicate service names.
- Prevention of appointments in the past.
- Protection against deletion of services with associated appointments.
- Deletion of pending or cancelled appointments only.
- Responsive design for desktop, tablet and mobile devices.

## Technologies

- Python 3.14
- Flask
- Flask-SQLAlchemy
- SQLite
- PostgreSQL
- Psycopg
- Gunicorn
- HTML5
- CSS3
- Jinja2
- uv
- Git and GitHub

## Database

The application uses two related database tables:

- Services: stores service names, descriptions, durations and prices.
- Appointments: stores client details, appointment dates, times, statuses and associated services.

The database uses a one-to-many relationship, where one service can have multiple appointments.

SQLite is used for local development, and PostgreSQL is used in the deployed application.

## Local Installation

Clone the repository:

```bash
git clone https://github.com/williamcarvalhodev/appointment-manager.git
cd appointment-manager
```

Install the dependencies using uv:

```bash
uv sync --frozen
```

Run the application in development mode:

```bash
uv run flask --app app run --debug
```

Open the application in a browser:

http://127.0.0.1:5000

The database tables are created automatically when the application starts.

For local SQLite development, ensure that the DATABASE_URL environment variable is not set.

## Deployment

The application is deployed on Render with a PostgreSQL database hosted on Neon.

The deployment configuration is:

- Language: Python 3
- Branch: main
- Build command: `uv sync --frozen`
- Start command: `uv run gunicorn app:app`

The PostgreSQL connection string is configured through the DATABASE_URL environment variable in Render.

Database credentials are not included in the source code.

## Testing

The application was manually tested in development and on the deployed version, including CRUD operations, form validation, database relationships, appointment statuses and responsive layouts.

## Project

UCD Professional Academy  
Full Stack Software Development  
Module 4 - Databases Assignment

This application is an academic demonstration and does not include user authentication. Only fictional customer information should be used.

## Acknowledgements

The application was developed using concepts and examples provided in the UCD Professional Academy course materials.

ChatGPT was used to assist with generate images, text, sample data, debugging and testing deployment.

## Author

William Carvalho