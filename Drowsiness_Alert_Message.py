import cv2
import mediapipe as mp
import threading
import winsound
import requests
import geocoder
import time
from datetime import datetime

# -- variables SETUP --
prev_time = 0
fps = 0

mp_face = mp.solutions.face_mesh
face_mesh = mp_face.FaceMesh(refine_landmarks=True)
cap = cv2.VideoCapture(0)
 # EAR_SETUP
EAR_THRESHHOLD_VALUE = 0.25  # Increased slightly to better detect eye closure with spectacles
Frame_LIMIT = 20           
OpenEye_RESET = 25

Closed_Frames = 0
Open_Frames = 0
alarm_running = False

 # WARNING STICKY SETUP
warning_persistence = 0
WARNING_DURATION = 40  
current_warning = ""

LEFT_EYE = [33,160,158,133,153,144]
RIGHT_EYE = [362,385,387,263,373,380]
LEFT_IRIS = [468, 469, 470, 471, 472]
RIGHT_IRIS = [473, 474, 475, 476, 477]
 
 # MAR_SETUP
YAWN_THRESHOLD_vALUE = 0.6
YAWN_Frames = 0
YAWN_LIMIT = 15

 # MESSAGE SETUP
BOT_TOKEN = "BOT_TOKEN"
CHAT_IDS = ["ID1", "ID2"] # List of chat IDs to receive alerts
telegram_sent = False

 # FACE DETECTION SETUP
NO_FACE_LIMIT = 20
NO_FACE_Frames = 0

# -- EAR FUNCTION --

def eye_ratio(landmarks, eye):
    point1 = landmarks[eye[0]]
    point2 = landmarks[eye[1]]
    point3 = landmarks[eye[2]]
    point4 = landmarks[eye[3]]
    point5 = landmarks[eye[4]]
    point6 = landmarks[eye[5]]

    Vertical_Point_1 = abs(point2.y - point6.y)
    Vertical_Point_2 = abs(point3.y - point5.y)
    Horizontal_Point_1 = abs(point1.x - point4.x)

    return (Vertical_Point_1 + Vertical_Point_2) / (2.0 * Horizontal_Point_1)

def play_alarm():
    global alarm_running
    while alarm_running:
        winsound.Beep(1200, 250)  
        time.sleep(0.05) 

# -- MAR FUNCTION --

def mouth_ratio(landmarks):

    upper = landmarks[13]
    lower = landmarks[14]
    left = landmarks[78]
    right = landmarks[308]

    vertical = abs(upper.y - lower.y)
    horizontal = abs(left.x - right.x)

    mar = vertical / horizontal
    return mar


# -- LOCATION FUNCTION --

def get_location():
    g = geocoder.ip('me')
    if g.ok:
        lat, lng = g.latlng
        city = g.city if g.city else "Unknown City"
        country = g.country if g.country else "Unknown Country"
        google_maps_link = f"https://www.google.com/maps?q={lat},{lng}"
        return {
            "address": f"{city}, {country}",
            "lat": lat,
            "lng": lng,
            "link": google_maps_link
        }
    else:
        return None

# -- MESSAGE FUNCTION --

def send_telegram_alert():
    
    def _send_thread():
        global telegram_sent
        try:
            location_data = get_location()
            time_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            if location_data:
                location_str = f"{location_data['address']}\n    📍 Lat/Lng: {location_data['lat']}, {location_data['lng']}\n    🔗 Live Location: {location_data['link']}"
            else:
                location_str = "Location unavailable"

            message = (
                            "🚨 DRIVER DROWSINESS ALERT\n\n"
                            "Driver is drowsy for a long time.\n\n"
                            "📍 Location Details:\n"
                            f"{location_data['address']}\n"
                            f"Lat/Lng: {location_data['lat']}, {location_data['lng']}\n"
                            f"Live Location: {location_data['link']}\n\n"
                            f"⏰ Time: {time_now}\n\n"
                            "Please check immediately."
                      )

            url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

            # Send to all chat IDs in the list
            for chat_id in CHAT_IDS:
                try:
                    data = {
                        "chat_id": chat_id,
                        "text": message
                    }
                    requests.post(url, data=data, timeout=10)
                    print(f"Telegram alert sent to {chat_id} successfully!")
                except Exception as e:
                    print(f"Error sending to {chat_id}: {e}")

        except Exception as e:
            print(f"General error in Telegram alert thread: {e}")
            # Reset only if overall thread failed significantly
            telegram_sent = False

    # Start the network request in a separate thread
    threading.Thread(target=_send_thread, daemon=True).start()


# -- MAIN LOOP --

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Calculate FPS
    curr_time = time.time()
    if prev_time != 0:
        fps = 1 / (curr_time - prev_time)
    prev_time = curr_time

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb)

    if results.multi_face_landmarks:
        NO_FACE_Frames = 0
        # Determine overall status
        status = "NORMAL"
        status_color = (0, 255, 0)
        
        if alarm_running:
            status = "DROWSY ALERT!"
            status_color = (0, 0, 255)
        elif YAWN_Frames > YAWN_LIMIT:
            status = "YAWN DETECTED"
            status_color = (0, 165, 255)
        elif warning_persistence > 0:
            status = "WARNING"
            status_color = (0, 0, 255)

        # Draw UI Side Panel
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (200, frame.shape[0]), (50, 50, 50), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)

        # Branding
        cv2.putText(frame, "SAFE DRIVE", (15, 30), cv2.FONT_HERSHEY_DUPLEX, 0.7, (255, 255, 255), 1)
        cv2.putText(frame, "MONITOR", (15, 55), cv2.FONT_HERSHEY_DUPLEX, 0.7, (255, 255, 255), 1)
        cv2.line(frame, (15, 70), (185, 70), (255, 255, 255), 1)

        for face in results.multi_face_landmarks:
            landmarks = face.landmark

            left_ratio = eye_ratio(landmarks, LEFT_EYE)
            right_ratio = eye_ratio(landmarks, RIGHT_EYE)
            ear = (left_ratio + right_ratio) / 2

            # Side Panel
            cv2.putText(frame, "TELEMETRY", (15, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            
            # EAR Progress BAR
            cv2.putText(frame, f"EAR: {round(ear,2)}", (15, 130), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            ear_bar_width = int(max(0, min(1, ear / 0.4)) * 150)
            cv2.rectangle(frame, (15, 140), (165, 150), (100, 100, 100), -1)
            cv2.rectangle(frame, (15, 140), (15 + ear_bar_width, 150), (0, 255, 0) if ear > EAR_THRESHHOLD_VALUE else (0, 0, 255), -1)

            mar = mouth_ratio(landmarks)
            cv2.putText(frame, f"MAR: {round(mar,2)}", (15, 180), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            mar_bar_width = int(max(0, min(1, mar / 1.0)) * 150)
            cv2.rectangle(frame, (15, 190), (165, 200), (100, 100, 100), -1)
            cv2.rectangle(frame, (15, 190), (15 + mar_bar_width, 200), (0, 255, 0) if mar < YAWN_THRESHOLD_vALUE else (0, 165, 255), -1)

            # Eye Closure detection
            if ear < EAR_THRESHHOLD_VALUE:
                Closed_Frames += 1
                Open_Frames = 0
            else:
                Open_Frames += 1
                Closed_Frames = 0

            # Start the Alarm
            if Closed_Frames > Frame_LIMIT and not alarm_running:
                alarm_running = True
                threading.Thread(target=play_alarm, daemon=True).start()

            if Closed_Frames > 150 and not telegram_sent:
                send_telegram_alert()
                telegram_sent = True

            # Stop the Alarm
            if Open_Frames > OpenEye_RESET:
                alarm_running = False
                telegram_sent = False

            # Displaying the warnings
            if warning_persistence > 0:
                warning_persistence -= 1

            # showing the alert (if alarm is running)
            if alarm_running:
                # Banner at Top for ALERT
                overlay_alert = frame.copy()
                cv2.rectangle(overlay_alert, (200, 0), (frame.shape[1], 80), (0, 0, 200), -1)
                cv2.addWeighted(overlay_alert, 0.8, frame, 0.2, 0, frame)
                
                cv2.putText(frame, "DROWSINESS DETECTED!", (250, 50), cv2.FONT_HERSHEY_DUPLEX, 1.0, (255, 255, 255), 2)
                cv2.putText(frame, "PULL OVER IMMEDIATELY", (320, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

            if mar > YAWN_THRESHOLD_vALUE:
                YAWN_Frames += 1
            else:
                YAWN_Frames = 0

            if YAWN_Frames > YAWN_LIMIT:
                # Banner at the Top for YAWNING
                overlay_yawn = frame.copy()
                cv2.rectangle(overlay_yawn, (200, 0), (frame.shape[1], 80), (0, 165, 255), -1)
                cv2.addWeighted(overlay_yawn, 0.8, frame, 0.2, 0, frame)
                
                cv2.putText(frame, "YAWNING DETECTED!", (250, 50), cv2.FONT_HERSHEY_DUPLEX, 1.0, (255, 255, 255), 2)
                cv2.putText(frame, "PLEASE TAKE A BREAK", (320, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

            # Status Box at the bottom of the side panel 
            cv2.putText(frame, "SYSTEM STATUS", (15, 250), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            cv2.rectangle(frame, (15, 260), (185, 300), (30, 30, 30), -1)
            cv2.putText(frame, status, (25, 288), cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)

    else:
        NO_FACE_Frames += 1
        # FACE NOT DETECTED in side panel 
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (200, frame.shape[0]), (50, 50, 50), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        cv2.putText(frame, "SAFE DRIVE", (15, 30), cv2.FONT_HERSHEY_DUPLEX, 0.7, (255, 255, 255), 1)
        cv2.putText(frame, "MONITOR", (15, 55), cv2.FONT_HERSHEY_DUPLEX, 0.7, (255, 255, 255), 1)
        cv2.line(frame, (15, 70), (185, 70), (255, 255, 255), 1)

        if NO_FACE_Frames > NO_FACE_LIMIT:
            warning_persistence = WARNING_DURATION
            current_warning = "NO FACE DETECTED!"
            
            # trigger alarm if no face is detected for too long
            if not alarm_running:
                alarm_running = True
                threading.Thread(target=play_alarm, daemon=True).start()
        
        # Display warning even if the FACE NOT DETECTED
        if warning_persistence > 0:
            cv2.putText(frame, "NO FACE", (15, 288), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            warning_persistence -= 1
        
        # Reset the other counters when face is not detected
        Closed_Frames = 0
        Open_Frames = 0
        YAWN_Frames = 0
        if NO_FACE_Frames < NO_FACE_LIMIT:
             alarm_running = False

    # Frames Per Second (FPS) and Clock at bottom right
    cv2.putText(frame, f"FPS: {int(fps)}", (frame.shape[1] - 80, frame.shape[0] - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    time_str = datetime.now().strftime("%H:%M:%S")
    cv2.putText(frame, time_str, (frame.shape[1] - 80, frame.shape[0] - 40), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    cv2.imshow("Driver Drowsiness Monitor", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
