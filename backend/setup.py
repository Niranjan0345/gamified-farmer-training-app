# ============================================================
# CELL 1 — Run this first in Google Colab to set up everything
# ============================================================

# Install all required Python packages
# Note: librosa==0.9.2 and opencv-python are pinned for Wav2Lip compatibility
get_ipython().system('pip install fastapi uvicorn pyngrok nest-asyncio python-multipart pydub SpeechRecognition groq google-generativeai "elevenlabs<1.0" torch torchvision torchaudio gtts "librosa==0.9.2" opencv-python')

# Install ffmpeg (required by pydub for audio conversion)
get_ipython().system('apt-get install -y ffmpeg')

# Clone the Wav2Lip repository
get_ipython().system('git clone https://github.com/Rudrabha/Wav2Lip.git')

# Download the face detection model
get_ipython().system("wget 'https://www.adrianbulat.com/downloads/python-fan/s3fd-619a316812.pth' -O 'Wav2Lip/face_detection/detection/sfd/s3fd.pth'")

# Download the Wav2Lip GAN model from Hugging Face
get_ipython().system("wget 'https://huggingface.co/camenduru/Wav2Lip/resolve/main/checkpoints/wav2lip_gan.pth' -O 'Wav2Lip/checkpoints/wav2lip_gan.pth'")

# Create temp directory for audio/video output
get_ipython().system('mkdir -p temp')

# Download the avatar image (Ramu Kaka face for Wav2Lip)
get_ipython().system('wget "https://i.ibb.co/Ygfy9FL/guru-jpeg.jpg" -O avatar.jpg')
