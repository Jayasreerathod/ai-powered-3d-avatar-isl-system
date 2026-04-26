import speech_recognition as sr

LANGUAGES = {
    "en": ("English", "en-IN", "en"),
    "hi": ("Hindi", "hi-IN", "hi"),
    "te": ("Telugu", "te-IN", "te")
}

def get_voice_input(selected_lang="en"):
    r = sr.Recognizer()
    r.pause_threshold = 1.5

    _, lang_code, lang_key = LANGUAGES.get(selected_lang, LANGUAGES["en"])

    with sr.Microphone() as source:
        print(f"\n▶ Listening in {LANGUAGES[selected_lang][0]}... Speak now")
        r.adjust_for_ambient_noise(source, duration=0.8)
        audio = r.listen(source)

    try:
        text = r.recognize_google(audio, language=lang_code)
        print("🗣 Recognized:", text)
        return text.lower(), lang_key

    except sr.UnknownValueError:
        print("❌ Could not understand speech")
        return None, None

    except sr.RequestError:
        print("❌ Speech service unavailable")
        return None, None