# TripWave — Bus Reservation System

A Flask-based web application for online bus ticket booking, allowing users to search routes, select seats, and manage reservations. Built with a unified design system, light/dark theming, and responsive Bootstrap layouts.

---

## Table of Contents

- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Architecture](#architecture)
- [Database Models](#database-models)
- [Routes & Endpoints](#routes--endpoints)
- [User Flow](#user-flow)
- [Features](#features)
- [Design System](#design-system)
- [Known Limitations](#known-limitations)
- [Running Locally](#running-locally)

---

## Tech Stack

| Layer       | Technology                                    |
|-------------|-----------------------------------------------|
| Backend     | Flask (Python)                                |
| ORM         | SQLAlchemy                                    |
| Database    | SQLite (`instance/tripwave.db`)               |
| Templating  | Jinja2 with template inheritance              |
| Frontend    | HTML5, CSS3, Vanilla JavaScript               |
| CSS         | Bootstrap 5.3.3 (CDN)                         |
| Icons       | Font Awesome 6.5.2 (CDN)                      |
| Fonts       | Inter (Google Fonts)                          |
| Auth        | Session-based + werkzeug password hashing     |
| Theming     | CSS variables + localStorage (light/dark)     |

---

## Project Structure

```
Bus Reservation System/
├── app.py                       # Application entry point — routes, models, context processor
├── data/
│   └── buses.json               # Bus catalog — single source of truth for routes
├── instance/
│   └── tripwave.db              # SQLite database (auto-created on first run)
├── static/
│   ├── css/
│   │   └── app.css              # Shared design system (variables, components, themes)
│   └── js/
│       └── app.js               # Theme toggle, sidebar collapse, active-link highlighting
├── templates/
│   ├── base.html                # Unified layout (navbar + conditional sidebar + footer)
│   ├── index.html               # Landing page
│   ├── signup.html              # User registration
│   ├── login.html               # User login
│   ├── dashboard.html           # User dashboard with stats + popular routes
│   ├── buses.html               # Bus listing, search, and filter
│   ├── booking.html             # Seat selection with live trip summary
│   ├── seat_selection.html      # Quick seat picker (alternate route)
│   ├── payment.html             # Payment form with booking summary
│   └── history.html             # Booking history with cancel option
└── docs/
    └── overview.md              # This file
```

---

## Architecture

### Template inheritance

All page templates extend [`base.html`](../templates/base.html), which provides:

- **Top navbar** — always visible. Shows brand, theme toggle, login/signup (logged out) or user chip + logout (logged in).
- **Sidebar** — appears only when `current_user` is set in session. Collapsible, state persisted via `localStorage`. Includes Dashboard, Available Buses, Booking History, Logout.
- **Footer** — always visible. Quick links adjust based on auth state.

### Context processor

`app.py` registers a context processor that injects `current_user` (email) and `current_name` (display name) into every template, so the layout can conditionally render the sidebar and user chip without each route having to pass them explicitly.

```python
@app.context_processor
def inject_user():
    return {
        'current_user': session.get('email'),
        'current_name': session.get('name'),
    }
```

### Static assets

The Flask `static/` folder serves shared CSS and JS. Templates link them via `url_for('static', filename='...')`.

---

## Database Models

### `User`

| Column     | Type          | Notes                                   |
|------------|---------------|-----------------------------------------|
| `id`       | Integer (PK)  |                                         |
| `name`     | String(100)   | Display name (not unique)               |
| `email`    | String(120)   | **Unique** — login identifier           |
| `password` | String(200)   | Hashed with werkzeug                    |

### `Booking`

| Column         | Type         | Notes                                       |
|----------------|--------------|---------------------------------------------|
| `id`           | Integer (PK) |                                             |
| `user_email`   | String(120)  | References the booking user's email         |
| `bus_name`     | String(100)  |                                             |
| `route`        | String(100)  |                                             |
| `seat_no`      | String(20)   | Comma-separated for multi-seat              |
| `price`        | String(20)   | Stored as string                            |
| `booking_time` | DateTime     | Defaults to current UTC (timezone-aware)    |

### Session keys
- `session['email']` — unique user identifier (used for auth checks and ownership)
- `session['name']`  — display name shown in the navbar and dashboard greeting

---

## Routes & Endpoints

| Route                    | Method    | Auth | Description                             |
|--------------------------|-----------|------|-----------------------------------------|
| `/`                      | GET       | No   | Landing page                            |
| `/signup`                | GET, POST | No   | User registration                       |
| `/login`                 | GET, POST | No   | User authentication                     |
| `/logout`                | GET       | Yes  | Clear session and redirect home         |
| `/dashboard`             | GET       | Yes  | Dashboard with stats and popular routes |
| `/buses`                 | GET       | No   | Bus listing with search and filters     |
| `/booking`               | GET       | No   | Seat selection for a chosen bus         |
| `/seat-selection`        | GET       | No   | Alternate quick seat picker             |
| `/payment`               | GET       | Yes  | Payment summary and form                |
| `/confirm-booking`       | GET       | Yes  | Saves booking to DB, redirects history  |
| `/history`               | GET       | Yes  | View and cancel past bookings           |
| `/cancel-booking/<id>`   | GET       | Yes  | Delete a booking by ID                  |

---

## User Flow

```
Landing Page (/)
    └── Sign Up / Login
            └── Dashboard ─── Stats + Popular Routes ──→ Buses (?search=…)
            └── Available Buses
                    ├── Search by route name
                    ├── Filter by type/rating
                    └── Book Now ──→ Seat Selection (/booking)
                            └── Pick seats → live total
                                    └── Proceed to Payment
                                            └── Card form → Pay
                                                    └── Confirm Booking
                                                            └── Booking History
                                                                    └── Cancel (with confirm prompt)
```

---

## Features

### Core
- **User Authentication** — Signup takes name, email, password, and confirm password; login is by email + password. Email is unique; display name is not. Passwords hashed via `werkzeug.security`. Server-side checks for missing fields, password mismatch, and duplicate email; errors surface via flash messages.
- **Bus Search** — Case-insensitive substring search by route across 8 predefined buses.
- **Interactive Seat Selection** — Visual grid with available, selected, booked, ladies-only, and driver seats. Live trip summary updates seat count and total in real time.
- **Booking Management** — Stores bus, route, seats, price, and timestamp. View, cancel, and refresh history.
- **Payment Flow** — UI-only card form with booking summary, supported brand badges, and security indicator. Submits to `/confirm-booking`.

### UX
- **Unified Navigation** — Top navbar and footer on every page (logged in or out).
- **Persistent Sidebar** — Available after login on all pages. Collapsible; state stored in `localStorage`.
- **Light / Dark Theme** — Toggle in the navbar on every page. Preference saved in `localStorage` and applied before paint to avoid flash.
- **Active Route Highlighting** — Sidebar marks the current page automatically.
- **Empty States** — Friendly messages when search returns nothing or booking history is empty.
- **Confirmation Prompts** — Cancel booking shows a JS confirm dialog.
- **Flash Messages** — Bootstrap dismissible alerts shown after signup, login errors, payment confirmation, and booking cancellation.
- **Responsive** — Sidebar collapses off-canvas on mobile; layout adapts via Bootstrap grid + custom breakpoints.

### Predefined Data
[`data/buses.json`](../data/buses.json) is the **single source of truth** — it holds ~29 buses across **10 routes**, with each route guaranteed at least 2 buses. `app.py` loads it once at import time into `AVAILABLE_BUSES`. The dashboard's popular-routes list is derived via `get_popular_routes()`, which groups by route, counts the buses, and tracks the minimum price per route. To add/edit a bus, just edit the JSON and restart Flask.

Routes with multiple operators (popular):
- Mumbai → Pune (5 buses)
- Delhi → Jaipur (4 buses)
- Pune → Bangalore (4 buses)
- Hyderabad → Mumbai (3 buses)
- Chennai → Bengaluru (3 buses)

Routes with 2 buses each:
- Nagpur → Pune, Goa → Pune, Mumbai → Surat, Indore → Mumbai, Bangalore → Chennai

---

## Design System

All styling is driven by CSS custom properties in [`static/css/app.css`](../static/css/app.css). Switching themes simply swaps the `data-theme` attribute on `<html>` and the variables cascade everywhere.

**Color tokens**
- `--bg`, `--surface`, `--border`, `--text`, `--text-muted`
- `--primary`, `--accent`, `--success`, `--danger`, `--warning`, `--pink`, `--navy`

**Layout tokens**
- `--sidebar-w` (250px) / `--sidebar-w-collapsed` (72px)
- `--navbar-h` (64px)
- `--radius-sm / md / lg`
- `--shadow-sm / md / lg`

**Reusable components**
- `.surface` — generic card container
- `.stat-card` — dashboard metric card
- `.bus-card` — bus listing card with left accent
- `.booking-card` — history entry card
- `.seat`, `.seat-board`, `.seat-legend`, `.seat-screen` — seat picker
- `.auth-shell`, `.auth-card`, `.form-icon-wrap` — login/signup pages
- `.feature-card`, `.hero` — landing page sections
- `.empty-state`, `.detail-row`, `.total-amount`, `.tag` — UI primitives

---

## Known Limitations

| Area             | Issue                                                                 |
|------------------|-----------------------------------------------------------------------|
| Security         | Hardcoded secret key; no CSRF protection; no server-side input validation |
| Payment          | Payment form is UI-only — no real gateway integration                 |
| Email            | Email is stored but never validated or verified                       |
| Session          | No session timeout or expiry                                          |
| Filters          | Bus type and rating filters on `/buses` are submitted but not applied server-side |
| Booking model    | `price` stored as string instead of numeric                           |
| Auth on booking  | `/booking`, `/buses`, `/seat-selection` are accessible without login  |

---

## Running Locally

**Prerequisites:** Python 3.x

```bash
pip install flask flask-sqlalchemy werkzeug
python app.py
```

The app starts at `http://127.0.0.1:5000` with debug mode enabled. The SQLite database is created automatically at `instance/tripwave.db` on the first run.

### After UI changes
If you edit `static/css/app.css` or `static/js/app.js`, do a hard refresh (Ctrl+F5) to bypass the browser cache.
