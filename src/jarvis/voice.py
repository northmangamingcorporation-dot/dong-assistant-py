"""Optional microphone and speech output adapters."""

from dataclasses import dataclass


class VoiceUnavailable(RuntimeError):
    """Raised when optional voice dependencies are not installed."""


@dataclass
class SystemVoice:
    """SpeechRecognition microphone input with pyttsx3 output."""

    def __post_init__(self) -> None:
        try:
            import speech_recognition as speech
            import pyttsx3
        except ImportError as exc:
            raise VoiceUnavailable(
                "voice mode requires optional dependencies; install with `pip install -e '.[voice]'`"
            ) from exc
        self._speech = speech
        self._recognizer = speech.Recognizer()
        self._engine = pyttsx3.init()

    def listen(self) -> str:
        with self._speech.Microphone() as microphone:
            self._recognizer.adjust_for_ambient_noise(microphone, duration=0.4)
            audio = self._recognizer.listen(microphone)
        try:
            return self._recognizer.recognize_google(audio)
        except self._speech.UnknownValueError:
            return ""

    def speak(self, message: str) -> None:
        self._engine.say(message)
        self._engine.runAndWait()

