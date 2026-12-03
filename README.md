# Invoice Management Website

A Flask-based invoice management app built as a small set of cooperating services: a web front end plus microservices for authentication, record storage (CRUD), PDF generation, and revenue reporting.

Users log in, create invoices for clients, view them from a dashboard, and (via the microservices) generate PDF invoices and report revenue.

## Features

- **User accounts:** register and log in with email and password (passwords hashed with Werkzeug)
- **JWT authentication:** token-based sessions with token validation and logout (token blacklist)
- **Invoice creation:** capture client name, address, email, description, and total
- **Dashboard:** list all invoices and open any invoice for a detailed view
- **PDF generation:** render an invoice to a branded PDF (logo, client info, description, total) with ReportLab
- **Revenue reporting:** monthly, yearly, and all-time revenue totals
- **Generic CRUD API:** create, read, update, and delete records over REST

## Architecture

```
Invoice-Mangement-Website/
├── Website/                  # Flask web app (UI)  ......... port 5000 (default)
│   ├── app.py
│   ├── templates/            # login, dashboard, create_invoice, invoice_view
│   └── static/               # style.css, assets/logo.jpg
└── Microservices/
    ├── Log-in/               # Auth service (MongoDB + JWT) ... port 5001
    ├── CRUD_MS/              # Record add/edit/delete/get ..... port 5004
    ├── Revenue_MS/           # Revenue totals ................. port 5005
    └── PDF_MS/               # PDF invoice generator .......... port 5006
```

The website's pages call the Login service directly from the browser (`/login`, `/check_token`). The Revenue service in turn calls the CRUD service to total up invoice records.

## Tech Stack

- **Language / framework:** Python, Flask
- **Database:** MongoDB (user accounts, via `flask-pymongo`)
- **Auth:** PyJWT, Werkzeug password hashing, Flask-CORS
- **PDFs:** ReportLab
- **Front end:** Jinja2 templates, HTML, CSS, vanilla JavaScript

## Getting Started

### Prerequisites

- Python 3.9+
- A MongoDB instance (local or [MongoDB Atlas](https://www.mongodb.com/atlas))

### 1. Clone the repository

```bash
git clone https://github.com/Fix-lt-Felix/Invoice-Management-Website.git
cd Invoice-Management-Website
```

### 2. Configure the Login service

Create `Microservices/Log-in/.env`:

```env
MONGO_URI=mongodb://localhost:27017/invoice_db
SECRET_KEY=replace-with-a-long-random-string
```

> Use your own values and **do not commit `.env`** (add it to `.gitignore`). If `SECRET_KEY` is not set, the service falls back to an insecure default.

### 3. Install and run each service

Each service has its own dependencies. Run each in its own terminal (a virtual environment per service is recommended):

```bash
# Login service  (port 5001)
cd Microservices/Log-in
pip install -r requirements.txt
python app.py

# CRUD service  (port 5004)
cd Microservices/CRUD_MS
pip install Flask
python app.py

# Revenue service  (port 5005)
cd Microservices/Revenue_MS
pip install -r requirements.txt requests
python app.py

# PDF service  (port 5006)
cd Microservices/PDF_MS
pip install -r requirements.txt
python app.py

# Website  (port 5000)
cd Website
pip install -r requirements.txt requests
python app.py
```

Then open **http://localhost:5000**.

## API Reference

All microservices use JSON over HTTP. Protected endpoints require the header `Authorization: Bearer <token>`.

### Login service (`:5001`)

| Method | Endpoint       | Description                                   |
| ------ | -------------- | --------------------------------------------- |
| POST   | `/register`    | Create a user (`first_name`, `last_name`, `dob`, `email`, `password`) |
| POST   | `/login`       | Log in with `email` and `password`; returns a JWT |
| GET    | `/check_token` | Validate a bearer token                       |
| POST   | `/logout`      | Revoke the current token                      |

### CRUD service (`:5004`)

| Method | Endpoint          | Description              |
| ------ | ----------------- | ------------------------ |
| POST   | `/records`        | Add a record             |
| GET    | `/records`        | List all records         |
| GET    | `/records/<id>`   | Get one record           |
| PUT    | `/records/<id>`   | Update a record          |
| DELETE | `/records/<id>`   | Delete a record          |

Each service folder also has its own README with request/response examples where available.

### Revenue service (`:5005`)

| Method | Endpoint                 | Description                                                    |
| ------ | ------------------------ | -------------------------------------------------------------- |
| GET    | `/report/total_revenue`  | Returns `monthly_revenue`, `yearly_revenue`, and `total_revenue` |

### PDF service (`:5006`)

| Method | Endpoint         | Description                                                    |
| ------ | ---------------- | -------------------------------------------------------------- |
| POST   | `/generate_pdf`  | Send `{"invoice": {name, address, email, description, total}}`; returns `invoice.pdf` |

## Current Limitations

- The website currently keeps invoices in an in-memory list, so they are lost when the server restarts. Wiring it to the CRUD service (and a persistent database) is the natural next step.
- The CRUD service also stores records in memory.
- The CRUD service only checks that a bearer token is present; it does not verify it with the Login service.
- Logout blacklists tokens in memory, and JWTs have no expiry.
- Service URLs and ports are hardcoded to `localhost`.

## Roadmap

- Persist invoices in a database
- Connect the website to the PDF and Revenue services (download PDF, revenue on the dashboard)
- Verify tokens in every service and add token expiry
- Line items, invoice status (draft / sent / paid), and multi-currency support
- Docker Compose setup to start all services together

## License

No license specified yet. Add one (for example MIT) to clarify how others may use this project.
