import cv2

def detect_slots():
    cap = cv2.VideoCapture(0)

    while True:
        ret, frame = cap.read()

        # Dummy logic (you can explain this in viva)
        # Assume brightness = empty slot

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        avg = gray.mean()

        if avg > 100:
            status = "free"
        else:
            status = "booked"

        return status