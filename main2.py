import speech_recognition as sr

def listen_to_microphone():
    recognizer = sr.Recognizer()
    mic = sr.Microphone()

    try:
        with mic as source:
            print("🔊 Please speak now...")
            recognizer.adjust_for_ambient_noise(source)
            audio = recognizer.listen(source)
            print("🎙️ Recognizing...")

            text = recognizer.recognize_google(audio)
            print("✅ You said:", text)
            return text

    except sr.UnknownValueError:
        print("❌ Sorry, I could not understand the audio.")
    except sr.RequestError as e:
        print("❌ API error:", e)

    return None


def is_read_intent(text):
    if text is None:
        return False
    keywords = ["read", "text", "tell me", "what is written", "what's written"]
    text = text.lower()
    return any(keyword in text for keyword in keywords)

# --- Run the steps ---
spoken_text = listen_to_microphone()
if is_read_intent(spoken_text):
    print("✅ Intent matched: Proceed to capture webcam.")
    # Next step: OCR logic here
else:
    print("❌ Intent not recognized: Ignoring command or ask again.")
