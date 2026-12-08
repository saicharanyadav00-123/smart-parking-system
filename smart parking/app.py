from flask import Flask, render_template, request, redirect, session, jsonify, flash, Response, url_for
from flask_sqlalchemy import SQLAlchemy
import qrcode
import cv2
import razorpay
from ultralytics import YOLO
import time
import threading
import os
from datetime import datetime, timedelta
import io
import base64

app = Flask(__name__)
app.secret_key = "secret123"

# -------- DATABASE CONFIGURATION -------- #
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# -------- RAZORPAY CONFIGURATION -------- #
RAZORPAY_KEY_ID = "rzp_test_SZVfreon3BKNAy"
RAZORPAY_KEY_SECRET = "6LYAmws6ycXV0iu1sbcbu6VI"
client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))

# -------- AI MODEL INITIALIZATION -------- #
model = YOLO("yolov8n.pt")

latest_frame = None
vehicle_detected = False
detected_vehicle_type = None

# -------- DATABASE MODELS -------- #
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(100))

class Location(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    contact = db.Column(db.String(20)) 

class Slot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    status = db.Column(db.String(20), default="free")
    slot_type = db.Column(db.String(10), default="car")
    location_id = db.Column(db.Integer, db.ForeignKey('location.id'))

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    slot_id = db.Column(db.Integer)
    expires_at = db.Column(db.DateTime) 

class VehicleLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    slot_id = db.Column(db.Integer)
    detected_at = db.Column(db.DateTime, default=datetime.now)

# -------- AI DETECTION (BACKGROUND THREAD) -------- #
def ai_detection():
    global latest_frame, vehicle_detected, detected_vehicle_type
    last_state = False

    with app.app_context():
        while True:
            if latest_frame is None:
                time.sleep(1)
                continue

            frame = latest_frame.copy()
            results = model(frame, verbose=False)

            detected = False
            v_type = None
            
            for r in results:
                for box in r.boxes:
                    cls = int(box.cls[0])
                    if cls in [2, 5, 7]:
                        detected = True
                        v_type = "car"
                    elif cls == 3:
                        detected = True
                        v_type = "bike"

            vehicle_detected = detected
            detected_vehicle_type = v_type

            if detected and not last_state and v_type:
                free_slot = Slot.query.filter_by(status="free", slot_type=v_type).first()
                if free_slot:
                    free_slot.status = "booked"
                    db.session.add(VehicleLog(slot_id=free_slot.id))
                    db.session.commit()

            last_state = detected
            time.sleep(2)

# -------- VIDEO STREAM GENERATOR -------- #
def generate_frames():
    global latest_frame, vehicle_detected, detected_vehicle_type
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not cap.isOpened():
        print("ERROR: Could not open camera.")
        return

    while True:
        success, frame = cap.read()
        if not success:
            break

        frame = cv2.resize(frame, (320, 240))
        latest_frame = frame

        if vehicle_detected:
            text = f"Detected: {detected_vehicle_type.upper()}"
            color = (0, 0, 255)
        else:
            text = "No Vehicle"
            color = (0, 255, 0)

        cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        _, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

# -------- AUTHENTICATION ROUTES -------- #
@app.route('/')
def home():
    return redirect('/login')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        if User.query.filter_by(username=request.form['username']).first():
            flash("User already exists!")
            return redirect('/register')
        new_user = User(username=request.form['username'], password=request.form['password'])
        db.session.add(new_user)
        db.session.commit()
        return redirect('/login')
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and user.password == request.form['password']:
            session['user_id'] = user.id
            return redirect('/dashboard')
        flash("Invalid credentials")
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

# -------- USER DASHBOARD & SEARCH -------- #
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')
        
    user = User.query.get(session['user_id'])
    
    if not user:
        session.clear()
        return redirect('/login')
        
    locations = []
    for loc in Location.query.all():
        total = Slot.query.filter_by(location_id=loc.id).count()
        free = Slot.query.filter_by(location_id=loc.id, status="free").count()
        
        free_cars = Slot.query.filter_by(location_id=loc.id, status="free", slot_type="car").count()
        free_bikes = Slot.query.filter_by(location_id=loc.id, status="free", slot_type="bike").count()
        
        locations.append({
            "id": loc.id, 
            "name": loc.name, 
            "total": total, 
            "free": free,
            "free_cars": free_cars,
            "free_bikes": free_bikes
        })
        
    return render_template('dashboard.html', username=user.username, locations=locations)

@app.route('/get_locations_data')
def get_locations_data():
    if 'user_id' not in session:
        return jsonify([])
    locations = Location.query.all()
    data = []
    for loc in locations:
        free_count = Slot.query.filter_by(location_id=loc.id, status="free").count()
        data.append({
            "id": loc.id,
            "name": loc.name,
            "lat": loc.latitude,
            "lon": loc.longitude,
            "free": free_count
        })
    return jsonify(data)

@app.route('/location_slots/<int:loc_id>')
def location_slots(loc_id):
    if 'user_id' not in session:
        return redirect('/login')
    slots = Slot.query.filter_by(location_id=loc_id).all()
    return render_template('location_slots.html', slots=slots, loc_id=loc_id)

@app.route('/get_slots/<int:loc_id>')
def get_slots(loc_id):
    slots = Slot.query.filter_by(location_id=loc_id).all()
    return jsonify([{"id": s.id, "status": s.status, "type": s.slot_type} for s in slots])

# -------- RAZORPAY PAYMENT & QR ROUTES -------- #
@app.route('/create_order/<int:slot_id>')
def create_order(slot_id):
    if 'user_id' not in session:
        return redirect('/login')
    slot = Slot.query.get(slot_id)
    if not slot or slot.status != "free":
        flash("Slot is no longer available.")
        return redirect('/dashboard')

    order_amount = 5000 if slot.slot_type == "car" else 2000 
    
    razorpay_order = client.order.create(dict(
        amount=order_amount, 
        currency='INR', 
        receipt=f"receipt_{slot_id}_{session['user_id']}"
    ))
    
    return render_template('checkout.html', 
                           order_id=razorpay_order['id'], 
                           amount=order_amount, 
                           key_id=RAZORPAY_KEY_ID, 
                           slot_id=slot_id)

@app.route('/verify_payment', methods=['POST'])
def verify_payment():
    try:
        payment_id = request.form.get('razorpay_payment_id')
        order_id = request.form.get('razorpay_order_id')
        signature = request.form.get('razorpay_signature')
        slot_id = request.form.get('slot_id')

        client.utility.verify_payment_signature({
            'razorpay_order_id': order_id, 
            'razorpay_payment_id': payment_id, 
            'razorpay_signature': signature
        })
        
        if not slot_id:
            flash("Error: Slot ID missing from payment response.")
            return redirect('/dashboard')

        slot = Slot.query.get(int(slot_id))
        if slot and slot.status == "free":
            slot.status = "booked"
            
            # THE FIX: We set expires_at to None so the timer pauses until scanned.
            db.session.add(Booking(user_id=session['user_id'], slot_id=slot.id, expires_at=None))
            db.session.commit()

            location = Location.query.get(slot.location_id)
            admin_contact = location.contact if location and location.contact else "Not Provided"

            qr_data = f"{session['user_id']}|{slot.id}"
            img = qrcode.make(qr_data)
            
            buf = io.BytesIO()
            img.save(buf, format='PNG')
            qr_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')

            # Display this text on the ticket until it's scanned
            exp_str = "Starts at Checkpoint"

            return render_template("ticket.html", qr_base64=qr_base64, expiry_time=exp_str, admin_contact=admin_contact)
            
        else:
            flash("Error: Slot was already booked by someone else.")
            return redirect('/dashboard')

    except razorpay.errors.SignatureVerificationError:
        flash("Payment verification failed: Invalid Signature.")
        return redirect('/dashboard')
    except Exception as e:
        flash(f"Server Error during ticket generation. Please contact Admin.")
        return redirect('/dashboard')

# -------- ADMIN ROUTES -------- #
@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        if request.form['username'] == "projectsai" and request.form['password'] == "teamproject":
            session['admin'] = True
            return redirect('/admin')
        flash("Invalid Admin Credentials")
    return render_template('admin_login.html')

@app.route('/admin')
def admin():
    if 'admin' not in session:
        return redirect('/admin_login')
    
    locations_data = []
    for loc in Location.query.all():
        all_slots = Slot.query.filter_by(location_id=loc.id).all()
        total = len(all_slots)
        free = sum(1 for s in all_slots if s.status == 'free')
        
        locations_data.append({
            "id": loc.id, 
            "name": loc.name, 
            "total": total, 
            "free": free,
            "slots": all_slots 
        })
        
    return render_template('admin.html', locations=locations_data)

@app.route('/reset_slots')
def reset_slots():
    if 'admin' not in session:
        return redirect('/admin_login')
    slots = Slot.query.all()
    for slot in slots:
        slot.status = "free"
    Booking.query.delete()
    db.session.commit()
    return redirect('/admin')

@app.route('/add_location', methods=['GET', 'POST'])
def add_location():
    if 'admin' not in session:
        return redirect('/admin_login')
    if request.method == 'POST':
        loc = Location(
            name=request.form['name'], 
            latitude=float(request.form['latitude']), 
            longitude=float(request.form['longitude']),
            contact=request.form.get('contact', 'N/A')
        )
        db.session.add(loc)
        db.session.commit()
        return redirect(f'/add_slots/{loc.id}')
    return render_template('add_location.html')

@app.route('/add_slots/<int:location_id>', methods=['GET', 'POST'])
def add_slots(location_id):
    if 'admin' not in session:
        return redirect('/admin_login')
    
    if request.method == 'POST':
        count = int(request.form['slots'])
        s_type = request.form['slot_type']
        
        if s_type == 'both':
            car_count = count // 2
            bike_count = count - car_count
            
            for _ in range(car_count):
                db.session.add(Slot(location_id=location_id, slot_type='car'))
            for _ in range(bike_count):
                db.session.add(Slot(location_id=location_id, slot_type='bike'))
                
        else:
            for _ in range(count):
                db.session.add(Slot(location_id=location_id, slot_type=s_type))
                
        db.session.commit()
        return redirect('/admin')
        
    return render_template('add_slots.html')

@app.route('/scan')
def scan_page():
    if 'admin' not in session:
        return redirect('/admin_login')
    return render_template('scan.html')

@app.route('/scan_qr', methods=['POST'])
def scan_qr():
    data = request.form.get('qr_data')
    try:
        user_id, slot_id = data.split("|")
        booking = Booking.query.filter_by(user_id=int(user_id), slot_id=int(slot_id)).first()
        
        if booking:
            # THE FIX: If expires_at is None, this is their first time arriving. Start the timer!
            if booking.expires_at is None:
                booking.expires_at = datetime.now() + timedelta(hours=1)
                db.session.commit()
                exp_time = booking.expires_at.strftime('%I:%M %p')
                return render_template("scan_result.html", status="success", message=f"Timer Started! Access Granted. Valid until {exp_time}.")
            
            # If they scan again later, check if the hour is up.
            else:
                if datetime.now() > booking.expires_at:
                    return render_template("scan_result.html", status="error", message="QR Code Expired. The 1-hour time limit has passed.")
                else:
                    exp_time = booking.expires_at.strftime('%I:%M %p')
                    return render_template("scan_result.html", status="success", message=f"Valid booking confirmed. Access Granted. Expires at {exp_time}.")
        else:
            return render_template("scan_result.html", status="error", message="Invalid QR. Booking not found in database.")
    except:
        return render_template("scan_result.html", status="error", message="QR processing failed")

@app.route('/admin_detect')
def admin_detect():
    return render_template('admin_detect.html')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/admin_logs')
def admin_logs():
    logs = VehicleLog.query.order_by(VehicleLog.detected_at.desc()).all()
    return render_template('admin_logs.html', logs=logs)

@app.route('/manage')
def manage_infrastructure():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    locations = Location.query.all()
    return render_template('manage.html', locations=locations)

@app.route('/delete_location', methods=['POST'])
def delete_location():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    location_id = request.form.get('location_id')
    if location_id:
        Slot.query.filter_by(location_id=location_id).delete()
        Location.query.filter_by(id=location_id).delete()
        db.session.commit()
        flash("Location and all associated slots terminated successfully.")
    return redirect(url_for('manage_infrastructure'))

@app.route('/delete_slot', methods=['POST'])
def delete_slot():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    slot_id = request.form.get('slot_id')
    if slot_id:
        Slot.query.filter_by(id=slot_id).delete()
        db.session.commit()
        flash(f"Slot #{slot_id} terminated successfully.")
    return redirect(url_for('manage_infrastructure'))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    threading.Thread(target=ai_detection, daemon=True).start()
    app.run(host="0.0.0.0", port=10000)