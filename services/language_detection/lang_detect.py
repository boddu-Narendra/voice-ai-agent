from langdetect import detect

def detect_language(text):
    """
    Detect the language of the given text.
    Returns language code like 'en', 'hi', 'ta'.
    """
    try:
        return detect(text)
    except Exception as e:
        print(f"Language detection failed: {e}")
        return "en"  # default to English