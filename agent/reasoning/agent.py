import json
from openai import OpenAI
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Check if API key is available
api_key = os.getenv("OPENAI_API_KEY")
if not api_key or api_key == "your_openai_api_key_here":
    print("Warning: OpenAI API key not set. AI features will be limited.")
    client = None
else:
    client = OpenAI(api_key=api_key)

def interpret_request(text, language="en"):
    """
    Use LLM to interpret user request and return structured intent.
    """
    if not client:
        # Fallback logic when OpenAI is not available
        text_lower = text.lower()

        # Simple keyword-based intent detection
        if any(word in text_lower for word in ['book', 'appointment', 'schedule', 'reserve']):
            intent = 'book'
        elif any(word in text_lower for word in ['cancel', 'remove', 'delete']):
            intent = 'cancel'
        elif any(word in text_lower for word in ['check', 'available', 'slots', 'availability']):
            intent = 'check_availability'
        elif any(word in text_lower for word in ['reschedule', 'change', 'modify']):
            intent = 'reschedule'
        else:
            intent = 'unknown'

        # Extract doctor name (simple heuristic)
        doctors = ['smith', 'johnson', 'patel', 'kumar', 'sharma']
        doctor = None
        for doc in doctors:
            if doc in text_lower:
                doctor = doc.title()
                break

        # Extract date (very basic)
        date = None
        if 'tomorrow' in text_lower:
            from datetime import datetime, timedelta
            tomorrow = datetime.now() + timedelta(days=1)
            date = tomorrow.strftime('%Y-%m-%d')
        elif 'today' in text_lower:
            from datetime import datetime
            date = datetime.now().strftime('%Y-%m-%d')

        # Extract time (very basic)
        time = None
        time_keywords = ['10', '2', '4', '9', '11', '1', '3', '5']
        for t in time_keywords:
            if t in text_lower:
                if t == '10':
                    time = '10:00'
                elif t == '2':
                    time = '14:00'
                elif t == '4':
                    time = '16:00'
                else:
                    time = f"{t}:00"
                break

        return {
            'intent': intent,
            'doctor': doctor,
            'date': date,
            'time': time
        }

    prompt = f"""
You are a healthcare appointment assistant.

Available actions: book, cancel, reschedule, check_availability

User request: "{text}"

Language: {language}

Return JSON with keys: intent, doctor (if applicable), date (if applicable), time (if applicable)
"""

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200
        )
        result_text = response.choices[0].message.content.strip()
        result = json.loads(result_text)
        return result
    except Exception as e:
        print(f"LLM error: {e}")
        return {"intent": "unknown"}