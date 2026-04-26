from text_to_sign.avatar_index import load_avatar_vocab

AVATAR_VOCAB = load_avatar_vocab()

STOP_WORDS = {
    "en": {"am", "is", "are", "the", "a", "an", "to", "of", "in", "on"},
    "hi": {"है", "हूँ", "थे", "का", "की", "के", "में"},
    "te": {"ఉంది", "ఉన్నాను", "కి", "లో"}
}

def normalize_words(text, lang="en"):
    words = text.lower().split()
    output = []

    for w in words:
        if w in STOP_WORDS.get(lang, set()):
            continue
        output.append(w)

    print(" ISL Gloss (raw):", " ".join(output))
    return output
