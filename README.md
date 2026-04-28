# 🚗 Driver Drowsiness Detection System

An AI-based real-time driver monitoring system that detects **drowsiness**, **yawning**, and **absence of face** using computer vision techniques.  
The system alerts the driver instantly and sends a **Telegram notification with live location** for enhanced safety.

---

## 📌 Features

- 👁️ Eye Closure Detection (EAR)
- 😮 Yawning Detection (MAR)
- 🚫 No Face Detection Warning
- 🔊 Real-time Alarm System
- 📍 Live Location Tracking
- 📩 Telegram Alert with Time & Location
- 📊 On-screen Telemetry (EAR, MAR, Status)
- ⚡ Real-time Performance (FPS Display)

---

## 🛠️ Technologies Used

- Python
- OpenCV
- MediaPipe
- Requests (Telegram API)
- Geocoder

---

## ⚙️ How It Works

1. Webcam captures live video  
2. Face landmarks detected using MediaPipe  
3. EAR & MAR are calculated  
4. If fatigue detected:
   - Alarm is triggered  
   - Telegram alert is sent  
   - Live location is shared  

---

## 🚀 Installation

--bash
- git clone https://github.com/your-username/Driver-Drowsiness-Detection.git
- cd Driver-Drowsiness-Detection

## 🧪 Virtual Environment Setup (Recommended)
python -m venv venv

Activate:
- Windows:
  venv\Scripts\activate
- Mac/Linux:
  source venv/bin/activate

📦 Install Dependencies
- pip install opencv-python mediapipe requests geocoder

▶️ Run the Project
- python main.py

## ⚠️ Important Note
Sensitive data like Telegram Bot Token and Chat IDs are not included for security reasons.  
Add your own credentials before running the project.

---

## 📈 Future Improvements

- Mobile app integration  
- Night detection improvement  
- Cloud storage  
- Driver identity recognition  

---

## 👨‍💻 Author

tejalKinjawade  

---

## ⭐ Support

If you like this project, give it a ⭐ on GitHub!
