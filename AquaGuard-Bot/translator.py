from gtts import gTTS
import tempfile
import os

LANGUAGES = {
    "English": {
        "code": "en",
        "speech_code": "en-IN",
    },
    "తెలుగు": {
        "code": "te",
        "speech_code": "te-IN",
    },
}


def get_language_code(language: str) -> str:
    return LANGUAGES.get(language, LANGUAGES["English"])["code"]


def get_speech_code(language: str) -> str:
    return LANGUAGES.get(language, LANGUAGES["English"])["speech_code"]


def text_to_speech(text: str, language: str):
    try:
        lang_code = get_language_code(language)

        tts = gTTS(
            text=text,
            lang=lang_code,
            slow=False
        )

        audio_file = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".mp3"
        )

        tts.save(audio_file.name)
        audio_file.close()

        return audio_file.name

    except Exception:
        return None


def cleanup_audio(path: str | None):
    if path and os.path.exists(path):
        try:
            os.remove(path)
        except OSError:
            pass