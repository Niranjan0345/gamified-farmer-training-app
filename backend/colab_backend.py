import os
import time
import shutil
import subprocess
import speech_recognition as sr
from fastapi import FastAPI, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from groq import Groq
import google.generativeai as genai
from elevenlabs import generate, set_api_key
from gtts import gTTS
from pydub import AudioSegment
import nest_asyncio
from pyngrok import ngrok
import uvicorn
import threading

# --- API KEYS ---
# ⚠️ Replace these with your own API keys before running!
GROQ_API_KEY = "your_groq_api_key_here"
GEMINI_API_KEY = "your_gemini_api_key_here"
ELEVENLABS_API_KEY = "your_elevenlabs_api_key_here"
NGROK_TOKEN = "your_ngrok_token_here"

# --- CLIENT INITIALIZATION ---
groq_client = Groq(api_key=GROQ_API_KEY)
genai.configure(api_key=GEMINI_API_KEY)
set_api_key(ELEVENLABS_API_KEY)

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)
app.mount("/temp", StaticFiles(directory="temp"), name="temp")


# ==========================================
# MODULE 1: PREBUILT DIAGNOSTIC VISION MODEL
# ==========================================
def analyze_crop_image(image_bytes):
    print("🌿 [Log] Sending image to Gemini for analysis...")
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        image_part = {"mime_type": "image/jpeg", "data": image_bytes}
        prompt = (
            "You are a crop disease expert. "
            "Identify the plant and any diseases. "
            "Keep it strictly under 2 sentences."
        )
        response = model.generate_content([prompt, image_part])
        print(f"🔬 [Log] Gemini Diagnosis: {response.text}")
        return response.text
    except Exception as e:
        print(f"❌ [Error] Gemini Vision failed: {e}")
        return "Image analysis failed."


# ==========================================
# MODULE 2: VERNACULAR NLP (GROQ)
# ==========================================
def get_tamil_groq_response(user_text):
    print(f"🧠 [Log] Sending text to Groq for Tamil processing: {user_text}")
    try:
        completion = groq_client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are Ramu Kaka, an expert Tamil farmer. "
                        "Reply ONLY in Tamil script. "
                        "Keep your answer very short (maximum 2 sentences)."
                    )
                },
                {"role": "user", "content": user_text}
            ],
            model="llama-3.3-70b-versatile",
        )
        tamil_text = completion.choices[0].message.content
        print(f"🗣️ [Log] Groq Tamil Output: {tamil_text}")
        return tamil_text
    except Exception as e:
        print(f"❌ [Error] Groq NLP failed: {e}")
        return "மன்னிக்கவும், என்னால் சிந்திக்க முடியவில்லை."


# ==========================================
# MODULE 3: GENERATIVE AUDIO-VISUAL SYNTHESIS
# ==========================================
def generate_elevenlabs_audio(text, filename):
    print("🔊 [Log] Generating audio...")
    filepath = f"temp/{filename}"
    mp3_filepath = "temp/temp_audio.mp3"

    try:
        audio_data = generate(
            text=text,
            voice="Adam",
            model="eleven_multilingual_v2"
        )
        with open(filepath, "wb") as f:
            f.write(audio_data)
        print("✅ [Log] ElevenLabs audio generated successfully.")
        return filepath
    except Exception as e:
        print(f"⚠️ [Warning] ElevenLabs Failed: {e}. Switching to free gTTS...")

        # 1. Generate MP3 with gTTS
        tts = gTTS(text=text, lang='ta', slow=False)
        tts.save(mp3_filepath)

        # 2. Convert MP3 to real WAV format using pydub for Wav2Lip
        sound = AudioSegment.from_mp3(mp3_filepath)
        sound.export(filepath, format="wav")

        print("✅ [Log] Fallback gTTS audio converted to proper WAV successfully.")
        return filepath


def generate_wav2lip_video(audio_filepath, output_filename):
    print("🎬 [Log] Generating Wav2Lip Video (This may take a minute)...")
    output_path = f"temp/{output_filename}"

    cmd = [
        "python", "Wav2Lip/inference.py",
        "--checkpoint_path", "Wav2Lip/checkpoints/wav2lip_gan.pth",
        "--face", "avatar.jpg",
        "--audio", audio_filepath,
        "--outfile", output_path,
        "--pads", "0", "20", "0", "0"
    ]
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ [Log] Video successfully generated!")
        return f"/temp/{output_filename}"
    except subprocess.CalledProcessError as e:
        print(f"❌ [Error] Wav2Lip Failed! Exact Error Output:")
        print(e.stderr)
        return None


# --- FASTAPI ENDPOINTS ---

@app.post("/analyze-crop")
async def analyze_crop(file: UploadFile = File(...)):
    print("\n" + "=" * 40)
    print("📥 [Log] New Crop Scan Request Received!")
    image_bytes = await file.read()

    english_diagnosis = analyze_crop_image(image_bytes)
    tamil_advice = get_tamil_groq_response(
        f"Translate and explain this diagnosis to a farmer: {english_diagnosis}"
    )
    audio_path = generate_elevenlabs_audio(tamil_advice, "diagnosis_audio.wav")
    video_url = generate_wav2lip_video(audio_path, "diagnosis_video.mp4")

    print("🚀 [Log] Sending response back to app!")
    return {"bot_text": tamil_advice, "video_url": video_url, "status": "success"}


@app.post("/talk")
async def talk_voice(file: UploadFile = File(...)):
    print("\n" + "=" * 40)
    print("🎤 [Log] New Voice Request Received!")
    raw_filename = f"temp/{file.filename}"
    wav_filename = "temp/converted.wav"

    with open(raw_filename, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    audio = AudioSegment.from_file(raw_filename)
    audio.export(wav_filename, format="wav")

    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(wav_filename) as source:
            audio_data = recognizer.record(source)
            user_text = recognizer.recognize_google(audio_data, language="ta-IN")
            print(f"🎙️ [Log] STT Recognized: {user_text}")
    except Exception:
        print("❌ [Error] Speech recognition failed.")
        return {"error": "Could not hear you. Please try again."}

    tamil_reply = get_tamil_groq_response(user_text)
    audio_path = generate_elevenlabs_audio(tamil_reply, "reply_audio.wav")
    video_url = generate_wav2lip_video(audio_path, "reply_video.mp4")

    print("🚀 [Log] Sending response back to app!")
    return {
        "user_text": user_text,
        "bot_text": tamil_reply,
        "video_url": video_url,
        "status": "success"
    }


# --- START NGROK TUNNEL & SERVER ---
ngrok.set_auth_token(NGROK_TOKEN)
public_url = ngrok.connect(8000).public_url
print("\n" + "=" * 50)
print(f"🚀 COPY THIS NGROK URL TO YOUR FRONTEND: {public_url}")
print("=" * 50 + "\n")

nest_asyncio.apply()


def run_server():
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="warning")


server_thread = threading.Thread(target=run_server)
server_thread.start()

# --- KEEP COLAB AWAKE TO SHOW LOGS ---
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("Server stopped.")
