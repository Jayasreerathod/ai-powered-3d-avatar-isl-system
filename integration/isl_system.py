from text_to_sign.speech_to_text import get_voice_input
from text_to_sign.translator import translate_to_english
from text_to_sign.play_avatar import play_sentence
from sign_to_text.mediapipe_recognition import recognize_sign

def run_terminal_app():
    print("\n=== ISL COMMUNICATION SYSTEM ===")
    print("1. Sign → Text → Avatar")
    print("2. Text → Avatar")
    print("3. Voice → Avatar")

    choice = input("Choose mode: ").strip()

    if choice == "1":
        word = recognize_sign()
        if word:
            print("Recognized sign:", word)
            play_sentence(word)

    elif choice == "2":
        sentence = input("Enter text: ")
        play_sentence(sentence)

    elif choice == "3":
        print("Choose language:")
        print("1. English")
        print("2. Hindi")
        print("3. Telugu")
        lang_map = {"1": "en", "2": "hi", "3": "te"}
        choice = input("Enter choice: ").strip()
        lang = lang_map.get(choice, "en")

        text, lang = get_voice_input(lang)
        if text:
            english_text = translate_to_english(text, lang)
            play_sentence(english_text)

    else:
        print("Invalid choice")

if __name__ == "__main__":
    run_terminal_app()