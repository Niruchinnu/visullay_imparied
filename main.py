from pydub import AudioSegment
import speech_recognition as sr

def mp3_to_text(mp3_path):
    # Convert MP3 to WAV
    sound = AudioSegment.from_mp3(mp3_path)
    wav_path = "converted.wav"
    sound.export(wav_path, format="wav")

    # Load WAV with SpeechRecognition
    recognizer = sr.Recognizer()
    with sr.AudioFile(wav_path) as source:
        audio = recognizer.record(source)

    # Recognize speech
    try:
        text = recognizer.recognize_google(audio)
        print("✅ Transcribed Text:", text)
        return text
    except sr.UnknownValueError:
        print("❌ Could not understand audio.")
    except sr.RequestError as e:
        print("❌ API Error:", e)

# Example usage
mp3_to_text("speak_now.mp3")
