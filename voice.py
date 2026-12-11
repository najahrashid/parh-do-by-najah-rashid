import hashlib
import os
from gtts import gTTS


def speak(text, folder="audio_cache"):
    """Turns Urdu text into an mp3 file and returns its path.
    Repeated text reuses the saved file, so replays are instant."""
    os.makedirs(folder, exist_ok=True)
    name = hashlib.md5(text.encode("utf-8")).hexdigest() + ".mp3"
    path = os.path.join(folder, name)
    if not os.path.exists(path):
        gTTS(text, lang="ur").save(path)
    return path