from gtts import gTTS
import os

def generate_speech(text, language='en', filename='response.mp3'):
    """
    Convert text to speech and save as audio file.
    Returns the filename.
    """
    try:
        tts = gTTS(text=text, lang=language, slow=False)
        filepath = os.path.join(os.getcwd(), filename)
        tts.save(filepath)
        return filepath
    except Exception as e:
        print(f"TTS error: {e}")
        return None