# text_to_speech.py
import pygame
from gtts import gTTS
import time
import tempfile
import os

class TextToSpeech:
    def __init__(self, language='en'):
        self.language = language
        pygame.mixer.init()

    def speak(self, text):
        print(f"[Speak] Speaking: {text}")

        # Create a temporary file for the speech
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmpfile:
            tts = gTTS(text=text, lang=self.language)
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
            os.remove(tmpfile_path)  # Clean up the temporary file
