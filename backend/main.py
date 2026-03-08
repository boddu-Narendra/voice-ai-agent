from fastapi import FastAPI, WebSocket
from fastapi.staticfiles import StaticFiles
import time
import os
from pathlib import Path

# Import our AI components
import sys
from pathlib import Path
import base64
import json
import tempfile
import os
project_root = Path(__file__).resolve().parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from agent.reasoning.agent import interpret_request
from agent.tools.tools import check_availability, book_appointment, cancel_appointment, reschedule_appointment
from services.language_detection.lang_detect import detect_language
from scheduler.appointment_engine import get_available_slots, book_slot, cancel_slot

# Try to import voice services, but don't fail if they're not available
try:
    from services.speech_to_text.stt import transcribe_audio
    from services.text_to_speech.tts import generate_speech
    VOICE_SERVICES_AVAILABLE = True
    print("Voice services loaded successfully")
except ImportError as e:
    print(f"Voice services not available: {e}")
    VOICE_SERVICES_AVAILABLE = False
    transcribe_audio = None
    generate_speech = None

app = FastAPI()

# serve frontend static files; compute directory relative to this file
base_dir = Path(__file__).resolve().parent
frontend_dir = base_dir.parent / "frontend"
app.mount("/static", StaticFiles(directory=str(frontend_dir)), name="static")

@app.get("/")
async def read_index():
    from fastapi.responses import FileResponse
    return FileResponse(frontend_dir / "index.html")

@app.get("/ws")
async def websocket_redirect():
    # This prevents the static file handler from interfering with WebSocket
    return {"error": "WebSocket endpoint"}


def process_user_request(text):
    """
    Process user request through the AI pipeline:
    1. Detect language
    2. Interpret intent using LLM
    3. Execute appropriate action
    4. Return response
    """
    try:
        # Step 1: Detect language
        language = detect_language(text)
        print(f"Detected language: {language}")

        # Step 2: Interpret request using AI agent
        intent_data = interpret_request(text, language)
        print(f"Interpreted intent: {intent_data}")

        # Step 3: Execute action based on intent
        response = execute_action(intent_data)

        return response

    except Exception as e:
        print(f"Error processing request: {e}")
        return "Sorry, I encountered an error processing your request. Please try again."


def execute_action(intent_data):
    """
    Execute the appropriate action based on the interpreted intent.
    """
    intent = intent_data.get("intent", "unknown")
    doctor = intent_data.get("doctor")
    date = intent_data.get("date")
    time = intent_data.get("time")

    if intent == "check_availability":
        if not doctor or not date:
            return "Please specify a doctor and date to check availability."

        available_slots = get_available_slots(doctor, date)
        if available_slots:
            slots_str = ", ".join(available_slots)
            return f"Available slots for Dr. {doctor} on {date}: {slots_str}"
        else:
            return f"No available slots for Dr. {doctor} on {date}."

    elif intent == "book":
        if not doctor or not date or not time:
            return "Please specify doctor, date, and time to book an appointment."

        if book_slot(doctor, date, time):
            return f"Appointment booked successfully with Dr. {doctor} on {date} at {time}."
        else:
            return f"Sorry, the slot with Dr. {doctor} on {date} at {time} is not available."

    elif intent == "cancel":
        # For simplicity, assume we cancel by doctor/date/time
        if not doctor or not date or not time:
            return "Please specify doctor, date, and time to cancel."

        if cancel_slot(doctor, date, time):
            return f"Appointment with Dr. {doctor} on {date} at {time} has been cancelled."
        else:
            return "No matching appointment found to cancel."

    elif intent == "reschedule":
        # This is simplified - in reality would need appointment ID
        return "Rescheduling feature is not yet implemented. Please cancel and book a new appointment."

    else:
        return "I'm not sure what you want to do. You can ask me to check availability, book, cancel, or reschedule appointments."


async def process_audio_request(base64_audio_data):
    """
    Process audio input: convert to text, then process as text request.
    Returns structured response with text and audio.
    """
    if not VOICE_SERVICES_AVAILABLE:
        return {
            'type': 'text',
            'text': 'Voice services are not available. Please use text input instead.'
        }

    try:
        # Decode base64 audio data
        audio_data = base64.b64decode(base64_audio_data)

        # Save to temporary file
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
            temp_file.write(audio_data)
            temp_file_path = temp_file.name

        try:
            # Transcribe audio to text
            transcribed_text = transcribe_audio(temp_file_path)
            print(f"Transcribed text: {transcribed_text}")

            # Process the transcribed text
            response_text = process_user_request(transcribed_text)

            # Generate audio response
            audio_file_path = generate_audio_response(response_text, transcribed_text)

            # Read audio file and encode as base64
            audio_base64 = None
            if audio_file_path and os.path.exists(audio_file_path):
                with open(audio_file_path, 'rb') as audio_file:
                    audio_base64 = base64.b64encode(audio_file.read()).decode('utf-8')
                os.remove(audio_file_path)  # Clean up

            return {
                'type': 'audio',
                'text': response_text,
                'transcribed_text': transcribed_text,
                'audio': audio_base64
            }

        finally:
            # Clean up temporary audio file
            if os.path.exists(temp_file_path):
                os.remove(temp_file_path)

    except Exception as e:
        print(f"Audio processing error: {e}")
        error_text = "Sorry, I couldn't process your voice input. Please try again or type your message."
        return {
            'type': 'text',
            'text': error_text
        }


def process_text_request(text):
    """
    Process text input and return structured response.
    """
    try:
        response_text = process_user_request(text)
        return {
            'type': 'text',
            'text': response_text
        }
    except Exception as e:
        print(f"Text processing error: {e}")
        return {
            'type': 'text',
            'text': "Sorry, I encountered an error processing your request."
        }


def generate_audio_response(response_text, original_text):
    """
    Generate audio response based on the response text and detected language.
    """
    if not VOICE_SERVICES_AVAILABLE or not generate_speech:
        return None

    try:
        # Detect language from original input
        detected_lang = detect_language(original_text)

        # Map detected language to TTS language codes
        lang_map = {
            'en': 'en',
            'hi': 'hi',
            'ta': 'ta'
        }

        tts_lang = lang_map.get(detected_lang, 'en')

        # Generate unique filename
        import uuid
        filename = f"response_{uuid.uuid4().hex}.mp3"

        audio_path = generate_speech(response_text, language=tts_lang, filename=filename)
        return audio_path

    except Exception as e:
        print(f"TTS generation error: {e}")
        return None


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            start_time = time.time()

            try:
                # Try to parse as JSON (for audio data)
                message = json.loads(data)
                if message.get('type') == 'audio':
                    # Handle audio input
                    response_data = await process_audio_request(message['data'])
                else:
                    # Handle text input
                    response_data = process_text_request(message.get('text', ''))
            except json.JSONDecodeError:
                # Handle plain text input
                response_data = process_text_request(data)

            end_time = time.time()
            latency = (end_time - start_time) * 1000  # ms
            print(f"Latency: {latency} ms")

            # Send response as JSON
            await websocket.send_json(response_data)

    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        print("WebSocket connection closed")


def process_user_request(text):
    """
    Process user request through the AI pipeline:
    1. Detect language
    2. Interpret intent using LLM
    3. Execute appropriate action
    4. Return response
    """
    try:
        # Step 1: Detect language
        language = detect_language(text)
        print(f"Detected language: {language}")

        # Step 2: Interpret request using AI agent
        intent_data = interpret_request(text, language)
        print(f"Interpreted intent: {intent_data}")

        # Step 3: Execute action based on intent
        response = execute_action(intent_data)

        return response

    except Exception as e:
        print(f"Error processing request: {e}")
        return "Sorry, I encountered an error processing your request. Please try again."


def execute_action(intent_data):
    """
    Execute the appropriate action based on the interpreted intent.
    """
    intent = intent_data.get("intent", "unknown")
    doctor = intent_data.get("doctor")
    date = intent_data.get("date")
    time = intent_data.get("time")

    if intent == "check_availability":
        if not doctor or not date:
            return "Please specify a doctor and date to check availability."

        available_slots = get_available_slots(doctor, date)
        if available_slots:
            slots_str = ", ".join(available_slots)
            return f"Available slots for Dr. {doctor} on {date}: {slots_str}"
        else:
            return f"No available slots for Dr. {doctor} on {date}."

    elif intent == "book":
        if not doctor or not date or not time:
            return "Please specify doctor, date, and time to book an appointment."

        if book_slot(doctor, date, time):
            return f"Appointment booked successfully with Dr. {doctor} on {date} at {time}."
        else:
            return f"Sorry, the slot with Dr. {doctor} on {date} at {time} is not available."

    elif intent == "cancel":
        # For simplicity, assume we cancel by doctor/date/time
        if not doctor or not date or not time:
            return "Please specify doctor, date, and time to cancel."

        if cancel_slot(doctor, date, time):
            return f"Appointment with Dr. {doctor} on {date} at {time} has been cancelled."
        else:
            return "No matching appointment found to cancel."

    elif intent == "reschedule":
        # This is simplified - in reality would need appointment ID
        return "Rescheduling feature is not yet implemented. Please cancel and book a new appointment."

    else:
        return "I'm not sure what you want to do. You can ask me to check availability, book, cancel, or reschedule appointments."


if __name__ == '__main__':
    import uvicorn
    print('Starting Voice AI Agent server on http://127.0.0.1:8001')
    uvicorn.run(app, host='127.0.0.1', port=8001)
