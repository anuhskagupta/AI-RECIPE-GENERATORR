import io

import speech_recognition as sr
from gtts import gTTS


def speech_to_text(audio_bytes):

    recognizer = sr.Recognizer()

    try:
        audio_file = io.BytesIO(audio_bytes)

        with sr.AudioFile(audio_file) as source:
            audio = recognizer.record(source)

        text = recognizer.recognize_google(
            audio,
            language="en-IN"
        )

        return text

    except sr.UnknownValueError:
        return "Sorry, I could not understand your voice."

    except sr.RequestError:
        return "Speech recognition service is unavailable."

    except Exception as error:
        return f"Voice error: {error}"


def text_to_speech(text):

    try:
        audio_buffer = io.BytesIO()

        tts = gTTS(
            text=text[:3000],
            lang="en"
        )

        tts.write_to_fp(audio_buffer)

        audio_buffer.seek(0)

        return audio_buffer

    except Exception as error:
        print("Voice output error:", error)
        return None