import json

import speech_recognition as sr

from Engine import config

_recognizer = sr.Recognizer()
_vosk_model = None


def _recognize_google(audio: sr.AudioData) -> str | None:
    try:
        return _recognizer.recognize_google(audio)
    except (sr.UnknownValueError, sr.RequestError):
        return None


def _recognize_vosk(audio: sr.AudioData) -> str | None:
    global _vosk_model
    try:
        import vosk
    except ImportError:
        return None

    if _vosk_model is None:
        try:
            _vosk_model = vosk.Model(config.VOSK_MODEL_PATH)
        except Exception:
            return None

    raw_data = audio.get_raw_data(convert_rate=16000, convert_width=2)
    kaldi = vosk.KaldiRecognizer(_vosk_model, 16000)
    kaldi.AcceptWaveform(raw_data)
    result = json.loads(kaldi.FinalResult())
    text = result.get("text", "").strip()
    return text or None


def listen_once(timeout: int = 5, phrase_time_limit: int = 8) -> str | None:
    try:
        with sr.Microphone() as source:
            _recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = _recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
    except sr.WaitTimeoutError:
        return None

    if config.STT_ENGINE == "vosk":
        return _recognize_vosk(audio)
    return _recognize_google(audio)
