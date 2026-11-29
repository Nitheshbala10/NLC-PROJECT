# NLC Material Request Tracker


A web-based material request and approval system developed as an NLC internship project. The application digitizes material request submission, administrative review and status tracking through separate user and administrator dashboards.

## Problem Statement

Manual material request workflows can make it difficult to track requests, prioritize requirements and communicate approval decisions. This project provides a centralized interface for submitting, reviewing and tracking material requests.

## Features

### User Module
- Login using CPF number, password and selected role.
- Personalized user dashboard.
- Submit material requests with material name, quantity, urgency and description.
- View personal request history and detailed request information.
- Track pending, approved and rejected requests.

### Admin Module
- View pending requests and requester information.
- Review material requirements, urgency and descriptions.
- Approve or reject requests.
- Access the complete request history.

### Authentication and Data Management
- Session-based authentication using Flask-Login.
- Role checks on protected routes.
- Password hashing using Werkzeug.
- Persistent storage using SQLite and SQLAlchemy.
- Required-field and positive-quantity validation.

## Technology Stack

| Layer | Technology |
| --- | --- |
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript, Jinja2 |
| UI framework | Bootstrap 5.1.3 |
| Database | SQLite |
| ORM | Flask-SQLAlchemy |
| Authentication | Flask-Login, Werkzeug |

## System Architecture

```mermaid
flowchart TD
    A[CPF and role-based login] --> B{Role}
    B -->|User| C[User dashboard]
    B -->|Admin| D[Admin dashboard]
    C --> E[Submit material request]
    E --> F[(SQLite database)]
    F --> D
    D --> G[Approve or reject]
    G --> F
    F --> H[Request history and status]
    H --> C
```

## Project Structure

```text
NLC-PROJECT/
└── python project NLC/
    ├── app.py
    ├── config.py
    ├── requirements.txt
    ├── database.db
    ├── instance/
    │   ├── database.db
    │   └── site.db
    ├── nbg.png
    ├── style.css
    ├── script.js
    └── templates/
        ├── base.html
        ├── login.html
        ├── user_dashboard.html
        ├── admin_dashboard.html
        ├── request_material.html
        └── request_history.html
```

## Getting Started

### Prerequisites

- Python 3.10 recommended for the legacy dependencies
- Git (if cloning the repository)
- A web browser and internet access for Bootstrap CDN assets

### Installation

```bash
git clone https://github.com/Nitheshbala10/NLC-PROJECT.git
cd NLC-PROJECT
cd "python project NLC"
python -m venv venv
```

Activate the virtual environment on Windows (Command Prompt):

```bat
venv\Scripts\activate.bat
```

On macOS or Linux:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
python -m pip install "SQLAlchemy<2" "Jinja2<3.1"
```

The additional constraints are recommended for compatibility with the older Flask and Flask-SQLAlchemy versions pinned in the repository.

Set a unique `SECRET_KEY` environment variable before running. For example, in PowerShell:

```powershell
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
```

Start the application:

```bash
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

The application creates database tables and seeds sample accounts when started directly. For local testing, consult the `create_tables()` function in `app.py` for the seeded demo accounts. Existing databases may already contain different credentials.

> This setup is based on source inspection; it has not been runtime-tested.

## Application Workflow

1. Select the appropriate role and sign in using CPF and password.
2. As a user, submit a material request with quantity, urgency and description.
3. The request is stored with a pending status.
4. As an administrator, review the pending request and approve or reject it.
5. Return to request history to view the updated status.

## Database Design

```mermaid
erDiagram
    USER ||--o{ MATERIAL_REQUEST : submits
    USER {
        int id PK
        string cpf UK
        string name
        string password
        string role
    }
    MATERIAL_REQUEST {
        int id PK
        string material_name
        int quantity
        string urgency
        text description
        string status
        datetime request_date
        int user_id FK
    }
```

The `password` field stores a password hash. Each material request belongs to one user.

## Screenshots

Screenshots are not included in the supplied source archive. Add screenshots of the login page, user dashboard, material request form, admin dashboard and request history here after running the application.

## Current Limitations and Development Notes

- The user dashboard template expects `latest_requests`, but the corresponding route does not currently supply it.
- The base template references `static/css/style.css` and `static/js/script.js`, while the supplied files are in the project root. Move the files to the referenced locations to enable custom styling and scripts; adjust image paths as needed.
- The application contains hardcoded demo credentials and a fallback secret key. Replace these before deployment.
- Approval and rejection currently use GET routes. Convert them to POST requests with CSRF protection for production use.
- Debug mode is enabled in the development entry point. Disable it before deployment.
- Review and exclude existing database files, cached Python files and any confidential information before publishing the repository.

## Future Enhancements

- Email notifications for request decisions.
- Search, filtering and pagination.
- Administrative remarks and approval audit logs.
- Inventory management integration.
- Improved dashboard analytics and reporting.
- Production database and deployment configuration.

## Learning Outcomes

This project demonstrates practical experience with full-stack web development, relational database modeling, role-based access control, form validation, session management and workflow automation.

## Author

**Nithesh S B** — [GitHub](https://github.com/Nitheshbala10)

Developed as an academic internship project. This repository is a prototype, not an official production NLC system.
