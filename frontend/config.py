
import os
from dotenv import load_dotenv

load_dotenv()

PROJECT_NAME = "Fluency Coach"

TAGLINE = "Understand your speech. Build your confidence."

DESCRIPTION = (
    "Speech disfluency detection system "
    "designed to support speech awareness and practice."
)

# Override with API_URL when the backend runs on a different host.
API_URL = os.getenv("API_URL", "http://localhost:8000")

PREDICT_ENDPOINT = f"{API_URL}/predict"

ALLOWED_AUDIO_TYPES = ["wav", "mp3"]
