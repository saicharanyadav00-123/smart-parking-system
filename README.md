# Smart Parking Place Finder
## With Slot Booking System

**Find a parking space. Book it in advance. Park with confidence.**

*A web-based parking discovery and booking platform with a direct landowner-to-driver model.*

---

## 1. Project Overview

Finding a safe and available parking space in busy areas can take time, increase fuel consumption, and add to traffic congestion. At the same time, many individuals and property owners have unused open land, driveways, or parking areas that could be used for paid parking.

**Smart Parking Place Finder with Slot Booking System** aims to connect these two needs through one online platform. Drivers can discover parking locations, check the number of available slots, choose a suitable vehicle type, book a slot, make an online payment, and receive a QR-based booking ticket.

A central idea of this project is **direct participation by landowners**:

- A person who owns suitable land can make that space available for parking through the platform.
- Drivers can find and book that parking space directly through the platform.
- The landowner and driver do not need a separate parking broker or middle person to arrange the booking.
- The platform supports paid bookings, so parking space can be offered as a source of income for the landowner.

The platform is intended to make parking more accessible while helping landowners make productive use of otherwise unused space.

### The problem we are addressing

Traditional parking often depends on drivers searching physically for a free space. Availability may not be visible before arrival, and booking or payment may be handled manually. This can cause delays, uncertainty, congestion, and poor use of available parking areas.

Our proposed solution brings parking discovery, slot information, reservation, payment, and entry verification into a single workflow.

### Main value proposition

| For drivers | For landowners |
|---|---|
| Find parking locations before travelling | Make unused or available land useful |
| View available car and bike slots | List parking capacity on the platform |
| Reserve a slot online | Receive paid bookings for parking |
| Pay online and receive a QR ticket | Manage the parking location and slots |
| Reduce time spent searching | Reach drivers without a separate broker |

> **Important product distinction:** The direct landowner-to-driver model is the platform's core business concept. In the currently supplied Flask code, location creation and slot management are performed through an admin dashboard. A dedicated landowner registration, owner dashboard, and owner self-service listing workflow are future development items unless implemented in additional files.

---

## 2. Features

### Driver / User features

- **User registration and login:** Users can create an account and sign in.
- **Parking discovery:** The dashboard displays parking locations added to the system.
- **Availability information:** Users can view total and free slots, including car and bike availability.
- **Slot selection:** Users can open a location and view its slots.
- **Vehicle categories:** The application supports car and bike slot types.
- **Online booking payment:** The booking flow creates a Razorpay order in INR.
- **QR ticket:** After successful payment verification, the application generates a QR code containing the user and slot identifiers.
- **Booking access validation:** An admin can scan the QR data to validate a booking and start its one-hour access window.

### Landowner and parking-provider concept

The platform is designed around allowing landowners to offer parking spaces directly. A landowner could make suitable land available, specify the parking location and capacity, and receive bookings from drivers using the platform.

The supplied application currently has admin-controlled location creation. The `Location` data model stores a location name, latitude, longitude, and contact number; the `Slot` model stores slot status, vehicle type, and its associated location. To deliver complete self-service landowner onboarding, the next version should add owner accounts, ownership verification, an owner dashboard, listing approval, and owner-specific booking and earnings views.

### Admin features currently present in the code

- Admin login.
- Add a parking location with name, coordinates, and contact details.
- Add car slots, bike slots, or a combination of both.
- View location-wise slot totals and free-slot counts.
- Manage parking infrastructure.
- Delete locations and associated slots.
- Delete individual slots.
- Reset slot statuses and remove booking records.
- Open the QR scanning page.
- View vehicle detection logs.
- View the camera-based vehicle detection page.

### AI and camera features

The main Flask application loads the `yolov8n.pt` YOLO model and uses OpenCV to capture camera frames. A background thread checks frames for selected vehicle classes and records a vehicle detection event. The supplied code recognizes selected YOLO classes as cars and bikes and can mark a free matching slot as booked when a new vehicle is detected.

**Implementation note:** The separate `slot_detection.py` file contains simple brightness-based placeholder logic, not a complete parking-space vision model. The supplied code does not demonstrate a complete number-plate OCR pipeline. These should be treated as planned or partial capabilities rather than guaranteed production features.

---

## 3. How the System Works

### Driver booking workflow

1. The driver registers or logs in.
2. The driver opens the dashboard and explores the available parking locations.
3. The driver checks the available slots at a selected location.
4. The driver selects a free slot for a car or bike.
5. The application creates a Razorpay payment order.
6. The driver completes the payment.
7. The server verifies the Razorpay payment signature.
8. If verification succeeds and the slot is still free, the application marks it as booked and creates a booking record.
9. The application generates a QR ticket for the booking.
10. At the parking checkpoint, an admin scans the QR data. On the first valid scan, the one-hour access timer starts.

### Landowner listing concept

The intended direct listing process is:

1. A landowner creates an owner account.
2. The landowner submits the parking space location, contact details, capacity, vehicle types, and applicable parking charges.
3. The platform verifies the listing and its suitability.
4. Once approved, the parking location becomes visible to drivers.
5. Drivers select a location and pay the displayed booking charge.
6. The booking is associated with the relevant parking location and slot.
7. The landowner can manage availability and review booking activity.

The owner registration, verification, pricing controls, and owner earnings workflow are **product requirements for the direct marketplace model**; they are not all implemented in the supplied source code yet.

### System architecture

```text
                 DRIVER / USER
                       |
              Register / Sign in
                       |
              Search parking places
                       |
            View location and free slots
                       |
                Select a slot
                       |
               Razorpay checkout
                       |
             Verify payment signature
                       |
               Confirm the booking
                       |
               Generate QR ticket
                       |
                QR checkpoint
                       |
              Validate and grant access
                       |
                 PARKING SPACE


       LANDOWNER (planned self-service workflow)
                       |
             Register and verify identity
                       |
             Submit land / parking details
                       |
               Listing approval
                       |
          Location and slots become visible
                       |
                Driver bookings


                    ADMIN
                      |
       Manage locations, slots and infrastructure
                      |
       Monitor QR scans, detection and system logs
```

### Booking charges in the current code

The supplied `app.py` creates Razorpay orders using the following amounts:

| Vehicle type | Amount sent to Razorpay | INR amount |
|---|---:|---:|
| Car | 5,000 paise | ₹50 |
| Bike | 2,000 paise | ₹20 |

These are the fixed amounts currently present in the code. They are **example implementation values**, not a configurable landowner-set tariff or a confirmed commercial pricing policy. A future owner dashboard should allow the landowner or platform to configure rates, duration, and applicable platform fees transparently.

---


---

## 4. Technology Stack

The supplied runnable application and dependency file indicate the following technologies:

| Technology / library | Purpose |
|---|---|
| Python | Main backend programming language |
| Flask | Web application and route handling |
| Flask-SQLAlchemy | Database models and ORM operations |
| SQLite | Database URI configured in the supplied `app.py` |
| OpenCV | Camera capture and image/frame processing |
| Ultralytics YOLO | Vehicle object detection |
| `qrcode` | QR ticket generation |
| Razorpay SDK | Online payment order creation and payment signature verification |
| Gunicorn | WSGI server specified in the deployment Procfile |
| HTML, CSS, JavaScript | Web interface technologies described in the project report |

**Database note:** The project report mentions MySQL, but the supplied `app.py` currently configures `sqlite:///database.db`. This README describes the code that was actually supplied. MySQL can be configured as a future deployment change.

### Main application data models

The current Flask application defines these database models:

- **User:** Stores a user ID, username, and password field.
- **Location:** Stores the parking location name, latitude, longitude, and contact number.
- **Slot:** Stores the slot status, slot type (`car` or `bike`), and related location ID.
- **Booking:** Stores the user ID, slot ID, and booking expiry time.
- **VehicleLog:** Stores the slot ID and vehicle detection timestamp.

### Important source files

| File | Role |
|---|---|
| `app.py` | Main Flask application, routes, database models, payment, QR and YOLO integration |
| `slot_detection.py` | Separate OpenCV brightness-based sample slot-status function |
| `requirements.txt` | Python package dependencies |
| `Procfile.txt` | Gunicorn startup command for deployment |
| `yolov8n.pt` | YOLOv8 nano model weights used by the application |

---

## 5. Installation and Setup

### Prerequisites

- Python 3.9 or a compatible Python version supported by the installed dependencies.
- pip.
- A web browser.
- Internet access for payment gateway operations.
- A webcam or camera if testing the camera detection feature.
- Razorpay test or live credentials, configured securely.

### 1. Clone or download the project

```bash
git clone <your-repository-url>
cd <project-folder>
```

If you have downloaded the source files directly, open a terminal in the folder containing `app.py`.

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\Scripts\activate
```

**macOS / Linux**
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

The supplied requirements file lists Flask, Flask-SQLAlchemy, qrcode, OpenCV, Razorpay, Ultralytics, and Gunicorn.

### 4. Check the YOLO model file

Ensure `yolov8n.pt` is in the same project directory as `app.py`, because the application loads the model using:

```python
model = YOLO("yolov8n.pt")
```

### 5. Configure payment credentials and secrets

Before running or publishing the application, move the Flask secret key and Razorpay credentials out of the source code and into environment variables. Use your own Razorpay test credentials for development. Never commit secret keys, passwords, or live payment credentials to GitHub.

A production configuration should also use secure password hashing, HTTPS, CSRF protection, proper session settings, and server-side authorization checks.

### 6. Run the application

```bash
python app.py
```

The supplied application starts Flask on port `10000` and creates the database tables when run as the main program.

Open this address in your browser:

```text
http://127.0.0.1:10000
```

The home route redirects to the login page.

### Deployment command

The supplied Procfile contains:

```text
web: gunicorn app:app
```

A hosting service that supports Gunicorn can use this command as its web process. Camera access, model availability, persistent storage, environment variables, and database configuration must be checked for the chosen hosting environment.

---


---

## 6. Payment, QR Ticket and Access Flow

### Payment

When a signed-in user selects a free slot, the application checks the slot status and creates a Razorpay order. The current code uses INR and fixed amounts based on vehicle type.

After checkout, the `/verify_payment` route receives the payment ID, order ID, signature, and slot ID. It verifies the payment signature before confirming the booking. If the slot remains free, it changes the slot status to `booked` and saves a booking record.

### QR ticket

After successful verification, the system generates a QR code containing:

```text
user_id|slot_id
```

The QR image is encoded and passed to the ticket page. The ticket also displays the parking location's contact number when one is available.

### Checkpoint verification

The admin scanning route looks up a booking using the user ID and slot ID decoded from the QR data.

- On the first valid scan, the application starts a one-hour timer.
- A later scan checks whether the expiry time has passed.
- A valid booking within the time limit receives an access-granted response.
- An unknown or invalid booking receives an error response.

**Current limitation:** The code shown implements QR data validation and a one-hour access timer. It does not show a complete exit workflow that automatically releases a slot after the vehicle leaves. A production version should implement reliable entry/exit events, booking status transitions, expiry handling, and slot release.

---

## 7. Project Structure

The following is a suggested folder layout for the supplied files and the Flask templates expected by the routes:

```text
smart-parking-place-finder/
│
├── app.py
├── slot_detection.py
├── requirements.txt
├── Procfile.txt
├── yolov8n.pt
│
├── templates/
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── location_slots.html
│   ├── checkout.html
│   ├── ticket.html
│   ├── admin_login.html
│   ├── admin.html
│   ├── add_location.html
│   ├── add_slots.html
│   ├── scan.html
│   ├── scan_result.html
│   ├── admin_detect.html
│   ├── admin_logs.html
│   └── manage.html
│
└── README.md
```

The template filenames above are referenced by `render_template()` calls in `app.py`. The HTML template files were not part of the uploaded source set, so confirm that they exist in your project before running the application.

---

## 8. Security and Production Readiness

This project is a prototype / academic project and should be hardened before handling real customers, landowner details, or payments.

Recommended work before public production use:

1. **Protect credentials:** Use environment variables for `SECRET_KEY` and Razorpay credentials. Rotate any credentials that have been exposed in source files.
2. **Hash passwords:** Replace plain-text password storage and comparison with a secure password-hashing method.
3. **Strengthen authorization:** Protect every admin-only route and ensure users can access only their own booking records. Add owner-specific permissions for listings.
4. **Validate payments:** Verify the payment signature and reconcile payment status with trusted gateway data. Add duplicate-request and replay protection.
5. **Prevent double booking:** Use database transactions and appropriate constraints or locking so two users cannot reserve the same slot simultaneously.
6. **Validate QR tickets:** Use an unguessable, signed booking token rather than exposing sequential user and slot IDs as the only QR content.
7. **Add booking lifecycle rules:** Define booking duration, cancellation, refund, no-show, entry, exit, and slot-release behaviour.
8. **Verify land listings:** Check landowner identity, authority to offer the property, location accuracy, safety, access, and local permissions.
9. **Protect personal data:** Collect only necessary information and define retention, privacy, and support processes.
10. **Use HTTPS and secure deployment settings:** Configure secure cookies, CSRF protection, logging, backups, monitoring, and error handling.

---


---

## 9. Current Scope and Future Enhancements

### Current implemented scope

Based on the supplied `app.py`, `requirements.txt`, `Procfile.txt`, and `slot_detection.py`, the current code includes:

- User registration, login, and logout.
- Admin login and admin dashboard.
- Parking location creation and management by admin.
- Car and bike slot creation.
- Location-wise free-slot information.
- Slot selection and Razorpay order creation.
- Payment signature verification.
- Booking record creation after successful payment verification.
- QR code generation and QR booking validation.
- One-hour timer starting on the first valid QR scan.
- OpenCV camera frame capture and YOLO-based vehicle detection thread.
- Vehicle detection log model and admin log route.

### Planned enhancements for the direct landowner marketplace

The following improvements are especially important to deliver the project's main landowner-to-driver concept:

| Enhancement | Why it matters |
|---|---|
| Landowner registration | Lets property owners join without depending on an administrator for every listing |
| Owner verification | Helps confirm that the person is authorized to offer the parking space |
| Owner dashboard | Lets owners add, edit, pause, and manage their own parking listings |
| Owner-defined pricing | Lets owners set charges based on vehicle type and duration, subject to platform rules |
| Booking and earnings dashboard | Shows reservations, payment status, fees, and owner payouts |
| Platform commission support | Defines how the platform earns revenue while keeping charges transparent |
| Location map and directions | Helps drivers reach the selected parking place |
| Booking cancellation and refunds | Provides clear handling for changed plans and failed bookings |
| Entry and exit tracking | Helps release a slot accurately after a vehicle leaves |
| Reviews and ratings | Builds trust between drivers and parking providers |
| Notifications | Sends booking, payment, expiry, and cancellation updates |
| Mobile-friendly interface | Makes the service easier to use while travelling |

### Suggested business model

The platform can support paid parking bookings. A possible model is:

- **Parking charge:** The driver pays the displayed fee to reserve/use a parking slot.
- **Landowner earnings:** The landowner receives the agreed parking revenue.
- **Platform fee (optional):** The platform may charge a clearly disclosed service fee or commission.
- **Transparent pricing:** The final amount, parking duration, cancellation terms, and any additional charges should be shown before payment.

The exact fee split, payout process, taxes, and refund policy need to be decided before commercial launch. The current code's ₹50 car and ₹20 bike values are fixed test/application values and do not implement this complete marketplace settlement model.

---

## 10. Known Limitations of the Supplied Version

- Landowners do not yet have a separate self-service account and dashboard in the supplied Flask code; admins add locations and slots.
- The payment amount is hard-coded by vehicle type; there is no owner-defined price or duration-based pricing.
- The configured database is SQLite, although the academic report describes MySQL.
- The separate `slot_detection.py` uses average image brightness as placeholder logic and should not be treated as reliable parking-slot detection.
- The YOLO code detects selected vehicle classes in camera frames; it does not by itself identify a specific vehicle's number plate.
- A complete OCR / number-plate recognition implementation is not present in the supplied Python files.
- The QR route starts a one-hour timer on first scan, but complete exit handling and automatic slot release are not shown.
- The app needs production security improvements before handling real user accounts and payments.
- The HTML templates referenced by the Flask routes were not included in the supplied files.

## 11. Conclusion

Smart Parking Place Finder with Slot Booking System is designed to make parking discovery and reservation easier while improving the use of available parking spaces. Drivers can find locations, check slot availability, pay online, and receive a QR-based ticket. The administrative tools support location and slot management, while camera-based vehicle detection provides an initial automation component.

Its key product direction is a **direct landowner-to-driver parking marketplace**. Instead of requiring a separate broker to arrange parking, a landowner should be able to list suitable land on the platform and receive paid bookings directly from drivers. This can create additional income opportunities for landowners and give drivers more parking choices.

The supplied code establishes several important building blocks for this vision. Owner onboarding, verified listings, owner-controlled pricing, transparent platform fees, payouts, and complete parking lifecycle management are the next major steps toward a production-ready service.

---

## License

No license file was included in the supplied project files. Add a `LICENSE` file and specify the intended license before making the repository public or accepting external contributions.

**Smart Parking Place Finder — Making every available space count.**
