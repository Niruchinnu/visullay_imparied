import re
import cv2
import pytesseract
import speech_recognition as sr
import threading
import time
import tempfile
import os
from queue import Queue
from gtts import gTTS
import playsound

# Path to Tesseract (update if needed)
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Queue for TTS
speech_queue = Queue()

# Lock for accessing the camera frame
frame_lock = threading.Lock()

# Global frame
latest_frame = None

# --------------- TTS using gTTS + playsound ----------------
def speak_worker():
    while True:
        text = speech_queue.get()
        if text:
            try:
                print(f"[TTS Worker] Speaking: {text}")
                tts = gTTS(text=text, lang='en')

                # Force the file to be created in the current directory
                temp_file = "temp_speech.mp3"
                tts.save(temp_file)

                # Check if file was created successfully
                if os.path.exists(temp_file):
                    playsound.playsound(temp_file)
                    os.remove(temp_file)  # Clean up the file after playing
                else:
                    print(f"[TTS ERROR] File not found: {temp_file}")
            except Exception as e:
                print(f"[TTS ERROR]: {e}")
        speech_queue.task_done()

def speak(text):
    print(f"[Speak] Queuing: {text}")
    speech_queue.put(text)

# --------------- Intent Matching ----------------
def is_valid_intent(text):
    keywords = ['read', 'text', 'read this', 'what is this']
    return any(kw in text.lower() for kw in keywords)

# --------------- Text Extraction ----------------
def extract_text_from_frame(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    result = pytesseract.image_to_string(gray)
    return result.strip()

def sanitize_text(text):
    # Remove non-ASCII and clean up
    return re.sub(r'[^\x00-\x7F]+', ' ', text).strip()

def speak_long_text(text):
    max_len = 100
    text = sanitize_text(text)
    sentences = re.split(r'[.?!]', text)
    for sentence in sentences:
        chunk = sentence.strip()
        if chunk:
            speak(chunk)

def trigger_text_reading():
    global latest_frame
    with frame_lock:
        if latest_frame is not None:
            text = extract_text_from_frame(latest_frame)
            if text:
                print("Text detected:", text)
                speak_long_text(f"The text says: {text}")
            else:
                speak("Text is unclear. Please adjust the paper or lighting.")
        else:
            speak("No camera frame available.")

# --------------- Voice Listener ----------------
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
                    trigger_text_reading()
                else:
                    speak("I didn't understand. Please say something like 'read text'.")
            except sr.WaitTimeoutError:
                continue
            except sr.UnknownValueError:
                speak("Sorry, I could not hear that. Try again.")
            except sr.RequestError:
                speak("Speech recognition service is not available.")
            time.sleep(1)

# --------------- Camera Feed ----------------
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
            continue

        with frame_lock:
            latest_frame = frame.copy()

        cv2.imshow("Camera - Press Q to Exit", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

# --------------- Start Threads ----------------
threading.Thread(target=camera_feed, daemon=True).start()
threading.Thread(target=speak_worker, daemon=True).start()

# Start listening in main thread
voice_listener()
