from deep_translator import GoogleTranslator

def translate_to_english(text, lang):
    """
    Translate Hindi/Telugu speech to English.
    English input passes through unchanged.
    """
    if lang == "en":
        return text.lower()

    try:
        translated = GoogleTranslator(
            source=lang,
            target="en"
        ).translate(text)

        print("🌍 Translated to English:", translated)
        return translated.lower()

    except Exception as e:
        print("❌ Translation failed:", e)
        return text.lower()
