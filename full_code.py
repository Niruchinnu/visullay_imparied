import re
import cv2
import pytesseract
import speech_recognition as sr
import pyttsx3
import threading
import time
from queue import Queue

# Path to Tesseract (ensure correct path for your system)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Setup TTS engine and queue
engine = pyttsx3.init()
engine.setProperty('rate', 150)
speech_queue = Queue()

# Lock for thread-safe frame access
frame_lock = threading.Lock()


def speak_worker():
    while True:
        text = speech_queue.get()
        if text:
            try:
                print(f"[TTS Worker] Speaking: {text}")

                # Re-initialize the engine each time
                local_engine = pyttsx3.init()
                local_engine.setProperty('rate', 150)
                local_engine.setProperty('volume', 1.0)

                local_engine.say(text)
                local_engine.runAndWait()
                local_engine.stop()

                print("[TTS Worker] Finished speaking.")
            except Exception as e:
                print(f"[TTS Worker] ERROR: {e}")
        speech_queue.task_done()

def speak(text):
    print(f"[Speak] Putting text in queue: {text}")  # Debugging: Check if text is put in the queue
    speech_queue.put(text)


# Intent detection (detect "read" or related commands)
def is_valid_intent(text):
    keywords = ['read', 'text', 'read this', 'what is this']
    return any(kw in text.lower() for kw in keywords)

# Extract text from image frame using Tesseract OCR
def extract_text_from_frame(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    result = pytesseract.image_to_string(gray)
    return result.strip()

# Voice input listener (listen for commands)
def voice_listener():
    recognizer = sr.Recognizer()
    mic = sr.Microphone()

    while True:
        print("[Waiting for user speech...]")
        with mic as source:
            recognizer.adjust_for_ambient_noise(source)
            try:
                audio = recognizer.listen(source, timeout=5)
                spoken_text = recognizer.recognize_google(audio)
                print("User said:", spoken_text)

                if is_valid_intent(spoken_text):
                    speak("Okay, I will now read the text in front of you.")
                    print("[Intent matched. Capturing text...]")
                    trigger_text_reading()
                else:
                    speak("I didn't understand. Please say something like 'read text'.")
            except sr.WaitTimeoutError:
                continue
            except sr.UnknownValueError:
                print("Could not understand audio.")
                speak("Sorry, I could not hear that. Try again.")
            except sr.RequestError:
                print("API unavailable.")
                speak("Speech recognition service is not available.")
            time.sleep(1)

# Sanitize extracted text (remove non-ASCII characters)
def sanitize_text(text):
    return re.sub(r'[^\x00-\x7F]+', ' ', text)  # remove non-ASCII characters

def trigger_text_reading():
    global latest_frame
    with frame_lock:  # Ensure exclusive access to latest_frame
        if latest_frame is not None:
            text = extract_text_from_frame(latest_frame)
            if text:
                print("Text detected:", text)
                text = sanitize_text(text)
                speak(f"The text says: {text}")
            else:
                speak("Text is unclear. Please adjust the paper or lighting.")
        else:
            speak("No camera frame available.")
            print("No camera frame available.")

# Camera feed function (captures video and updates latest_frame)
def camera_feed():
    global latest_frame
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Error: Could not open webcam.")
        speak("Error: Could not access the camera.")
        return

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to capture frame.")
            continue

        with frame_lock:  # Ensure thread-safe access to latest_frame
            latest_frame = frame.copy()

        cv2.imshow("Camera - Press Q to Exit", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

# Global variable for storing the latest frame
latest_frame = None

# Start background threads
threading.Thread(target=camera_feed, daemon=True).start()
threading.Thread(target=speak_worker, daemon=True).start()

# Main thread runs listener
voice_listener()
