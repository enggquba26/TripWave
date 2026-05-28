import json
from pathlib import Path
from datetime import datetime, timezone
from flask import Flask, render_template, request, redirect, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.secret_key = "tripwave"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tripwave.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


@app.context_processor
def inject_user():
    return {
        'current_user': session.get('email'),
        'current_name': session.get('name'),
    }

# ---------------- DATABASE TABLES ---------------- #

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)


class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_email = db.Column(db.String(120), nullable=False)
    bus_name = db.Column(db.String(100))
    route = db.Column(db.String(100))
    seat_no = db.Column(db.String(20))
    price = db.Column(db.String(20))
    booking_time = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


# ---------------- AVAILABLE BUSES ---------------- #
BUSES_FILE = Path(__file__).parent / 'data' / 'buses.json'

with open(BUSES_FILE, encoding='utf-8') as f:
    AVAILABLE_BUSES = json.load(f)


def get_popular_routes():
    grouped = {}
    for b in AVAILABLE_BUSES:
        route = b['route']
        price = int(b['price'])
        entry = grouped.setdefault(route, {'route': route, 'bus_count': 0, 'min_price': price})
        entry['bus_count'] += 1
        entry['min_price'] = min(entry['min_price'], price)
    return sorted(grouped.values(), key=lambda r: (-r['bus_count'], r['min_price']))


# ---------------- HOME ---------------- #

@app.route('/')
def home():
    return render_template('index.html')


# ---------------- SIGNUP ---------------- #

@app.route('/signup', methods=['GET', 'POST'])
def signup():

    if request.method == 'POST':

        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')

        if not name or not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('signup.html', name=name, email=email)

        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('signup.html', name=name, email=email)

        if User.query.filter_by(email=email).first():
            flash('An account with this email already exists.', 'danger')
            return render_template('signup.html', name=name, email=email)

        user = User(
            name=name,
            email=email,
            password=generate_password_hash(password),
        )

        db.session.add(user)
        db.session.commit()

        flash('Account created. Please log in.', 'success')
        return redirect('/login')

    return render_template('signup.html')


# ---------------- LOGIN ---------------- #

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            session['email'] = user.email
            session['name'] = user.name
            return redirect('/dashboard')

        flash('Invalid email or password.', 'danger')
        return render_template('login.html', email=email)

    return render_template('login.html')


# ---------------- DASHBOARD ---------------- #

@app.route('/dashboard')
def dashboard():

    if 'email' in session:
        return render_template(
            'dashboard.html',
            name=session.get('name'),
            routes=get_popular_routes(),
            total_buses=len(AVAILABLE_BUSES),
        )

    return redirect('/login')


# ---------------- BUSES ---------------- #

@app.route('/buses')
def buses():

    search = request.args.get('search', '').strip()
    bus_type = request.args.get('type', '').strip()
    rating = request.args.get('rating', '').strip()

    filtered = AVAILABLE_BUSES

    if search:
        filtered = [b for b in filtered if search.lower() in b['route'].lower()]

    if bus_type:
        filtered = [b for b in filtered if b['type'].lower() == bus_type.lower()]

    if rating:
        try:
            min_rating = float(rating)
            filtered = [b for b in filtered if float(b['rating']) >= min_rating]
        except ValueError:
            pass

    return render_template('buses.html', buses=filtered)


# ---------------- BOOKING ---------------- #

@app.route('/booking')
def booking():

    route = request.args.get('route')
    bus = request.args.get('bus')
    price = request.args.get('price')

    return render_template('booking.html', route=route, bus=bus, price=price)


# ---------------- PAYMENT ---------------- #

@app.route('/payment')
def payment():

    if 'email' not in session:
        return redirect('/login')

    route = request.args.get('route')
    seat = request.args.get('seat')   # "1,2,3"
    bus = request.args.get('bus')
    price = request.args.get('price') # total price

    if not route or not seat or not bus or not price:
        return redirect('/buses')

    seat_list = seat.split(",")
    seat_count = len(seat_list)

    price = int(price)

    price_per_seat = price // seat_count if seat_count else 0

    return render_template(
        'payment.html',
        route=route,
        bus=bus,
        seats=seat_list,
        seat_count=seat_count,
        price_per_seat=price_per_seat,
        total_price=price
    )

# ---------------- HISTORY ---------------- #

@app.route('/history')
def history():

    if 'email' not in session:
        return redirect('/login')

    bookings = Booking.query.filter_by(
        user_email=session['email']
    ).order_by(Booking.booking_time.desc()).all()

    return render_template('history.html', bookings=bookings)


# ---------------- CANCEL BOOKING ---------------- #

@app.route('/cancel-booking/<int:booking_id>')
def cancel_booking(booking_id):

    if 'email' not in session:
        return redirect('/login')

    booking = Booking.query.get(booking_id)

    if booking and booking.user_email == session['email']:
        db.session.delete(booking)
        db.session.commit()
        flash('Booking cancelled.', 'success')

    return redirect('/history')

# ---------------- CONFIRM BOOKING ---------------- #


@app.route('/confirm-booking')
def confirm_booking():

    if 'email' not in session:
        return redirect('/login')

    route = request.args.get('route')
    seat = request.args.get('seat')
    bus = request.args.get('bus')
    price = request.args.get('price')

    db.session.add(Booking(
        user_email=session['email'],
        bus_name=bus,
        route=route,
        seat_no=seat,
        price=price
    ))
    db.session.commit()

    flash('Payment successful! Your booking is confirmed.', 'success')
    return redirect('/history')

# ---------------- LOGOUT ---------------- #

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


# ---------------- SEAT PAGE ---------------- #

@app.route('/seat-selection')
def seat_selection():
    return render_template('seat_selection.html')


# ---------------- MAIN ---------------- #

if __name__ == "__main__":

    with app.app_context():
        db.create_all()

    app.run(debug=True)