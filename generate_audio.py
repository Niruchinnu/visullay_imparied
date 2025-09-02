import pygame
from gtts import gTTS
import time
import tempfile
import os

# Initialize pygame mixer
pygame.mixer.init()


def speak(text):
    print(f"[Speak] Speaking: {text}")

    # Create a temporary file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmpfile:
        tts = gTTS(text=text, lang='en')
        tts.save(tmpfile.name)
        tmpfile_path = tmpfile.name

    try:
        # Load and play the audio file
        pygame.mixer.music.load(tmpfile_path)
        pygame.mixer.music.play()

        # Wait until the audio is done playing
        while pygame.mixer.music.get_busy():
            time.sleep(0.1)

        # Stop the music and unload it
        pygame.mixer.music.stop()
        pygame.mixer.music.unload()  # This line is important

    finally:
        os.remove(tmpfile_path)  # Now it's safe to delete


# Test the speaking
speak("Hello, this is the first message.")
speak("Now this is the second message.")
speak("And finally, this is the third message.")

print("All speech tasks completed.")