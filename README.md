# Mini Event RSVP System – Backend

A RESTful backend for the **Mini Event RSVP System** built using **Django** and **Django REST Framework (DRF)**. The backend provides APIs for user registration, authentication, event management, and RSVP processing.

The project follows a layered architecture consisting of Models, Serializers, Views, and URL routing. Django REST Framework serializers handle validation and data serialization, while Django ORM is used for all database operations.

---

## Features

- User registration
- UEmail and password authentication
- Create new events
- Retrieve all events
- Submit or update RSVP status
- View attendees for an event
- Input validation using DRF serializers
- Database operations using Django ORM

---

## Tech Stack

- Python
- Django
- Django REST Framework
- Microsoft SQL Server (SQL Server Express)

---

## Project Structure

```text
backend/
├── api/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── permissions.py
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── ...
│
├── database/
│   └── schema.sql
│
├── manage.py
├── requirements.txt
└── README.md
```

---

## API Endpoints

### Authentication

| Method | Endpoint              | Description                   |
| ------ | --------------------- | ----------------------------- |
| POST   | `/api/auth/register/` | Register a new user           |
| POST   | `/api/auth/login/`    | Login with email and password |

### Events

| Method | Endpoint       | Description         |
| ------ | -------------- | ------------------- |
| GET    | `/api/events/` | Retrieve all events |
| POST   | `/api/events/` | Create a new event  |

### RSVP

| Method | Endpoint                            | Description                     |
| ------ | ----------------------------------- | ------------------------------- |
| POST   | `/api/events/<event_id>/rsvp/`      | Create or update an RSVP        |
| GET    | `/api/events/<event_id>/attendees/` | Retrieve attendees for an event |

---

## Database Schema

### User

- id
- name
- email
- password_hash

### Event

- id
- title
- description
- date_time
- location
- created_by

### RSVP

- id
- event
- user
- status

---

## Installation

### 1. Clone the repository

```bash
git clone <https://github.com/Saba-Anver/event-management-backend>
```

### 2. Navigate to the backend folder

```bash
cd backend
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows**

```bash
venv\Scripts\activate
```

**macOS / Linux**

```bash
source venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure the database

This project uses **Microsoft SQL Server**.

1. Create a SQL Server database.
2. Execute the SQL script located at:

```text
database/schema.sql
```

3. Update the SQL Server connection settings in `config/settings.py`.

> **Note:** The database schema is created using the provided SQL Server script. The application's initial Django migration (api.0001_initial) is adopted using --fake-initial so that Django can track the existing schema.

### 7. Run the development server

```bash
python manage.py runserver
```

The API will be available at:

```text
http://127.0.0.1:8000/
```

---

## Notes

- Microsoft SQL Server is used as the database.
- The database schema is created using the provided SQL script.
- Django ORM is used for all database operations.
- Passwords are securely hashed using Django's built-in authentication system.
- Each user can have only one RSVP per event.
- Submitting another RSVP updates the existing record instead of creating a duplicate.
- Event date and time values are exchanged using ISO 8601 format.
- The application models are tracked using Django migrations.
- The initial migration was applied using `--fake-initial` because the SQL Server schema already existed.

---

## Frontend

The Flutter frontend for this project is maintained in a separate repository.

The Flutter frontend is available at:

https://github.com/Saba-Anver/event_management-frontend
