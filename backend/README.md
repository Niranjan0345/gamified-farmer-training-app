# 🌾 Gamified Farmer Training App — Backend

This backend is designed to run in **Google Colab** using FastAPI + ngrok.  
It powers the AI avatar (Ramu Kaka) with Tamil voice, crop disease analysis, and lip-sync video generation.

---

## 🧩 Architecture

```
Frontend (Expo/React Native)
        ↕ HTTP via ngrok tunnel
Backend (FastAPI on Google Colab)
    ├── Gemini Vision  → Crop disease diagnosis
    ├── Groq LLM       → Tamil NLP responses
    ├── ElevenLabs     → Tamil voice synthesis (with gTTS fallback)
    └── Wav2Lip        → Lip-sync avatar video generation
```

---

## 🚀 How to Run in Google Colab

### Step 1 — Run `setup.py` (Cell 1)
Copy and paste the contents of `setup.py` into a Colab cell and run it.  
This installs all dependencies, clones Wav2Lip, downloads model weights, and fetches the avatar image.

```
⚠️ If "Wav2Lip already exists" warning appears — that's OK, just ignore it.
```

### Step 2 — Run `colab_backend.py` (Cell 2)
Copy and paste the contents of `colab_backend.py` into a new Colab cell.

**Before running**, replace the placeholder API keys at the top of the file:

```python
GROQ_API_KEY      = "your_groq_api_key_here"
GEMINI_API_KEY    = "your_gemini_api_key_here"
ELEVENLABS_API_KEY = "your_elevenlabs_api_key_here"
NGROK_TOKEN       = "your_ngrok_token_here"
```

### Step 3 — Copy the ngrok URL
After running, the cell will print:

```
🚀 COPY THIS NGROK URL TO YOUR FRONTEND: https://xxxx.ngrok-free.app
```

Paste this URL into the frontend app's API config file so it points to your running backend.

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/analyze-crop` | Upload a crop image → returns Tamil advice + lip-sync video URL |
| POST | `/talk` | Upload a voice file (Tamil) → returns transcription + Tamil reply + lip-sync video URL |

---

## 🔑 API Keys Required

| Service | Purpose | Get it at |
|---------|---------|-----------|
| [Groq](https://console.groq.com) | Tamil LLM responses | console.groq.com |
| [Google Gemini](https://aistudio.google.com) | Crop disease vision model | aistudio.google.com |
| [ElevenLabs](https://elevenlabs.io) | Tamil voice synthesis | elevenlabs.io |
| [ngrok](https://ngrok.com) | Expose Colab to internet | ngrok.com |

---

## 🗂️ File Structure

```
backend/
├── colab_backend.py   # Main FastAPI server (run this in Colab Cell 2)
├── setup.py           # Installation script  (run this in Colab Cell 1)
├── requirements.txt   # Python dependencies
└── README.md          # This file
```
