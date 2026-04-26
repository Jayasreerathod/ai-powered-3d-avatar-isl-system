import os
import string

AVATAR_PATH = "datasets/INDIAN SIGN LANGUAGE ANIMATED VIDEOS"

# Words commonly dropped in ISL gloss
STOP_WORDS = {
    "am", "is", "are", "was", "were",
    "the", "an", "a", "of", "for", "in", "on", "to"
}

def normalize(text):
    """
    Normalize text:
    - lowercase
    - remove punctuation
    - remove spaces
    """
    return text.lower().translate(str.maketrans("", "", string.punctuation)).replace(" ", "")

def build_avatar_index():
    """
    Build a lookup dictionary:
    normalized_name -> actual video path
    """
    avatar_index = {}
    if not os.path.exists(AVATAR_PATH):
        return avatar_index

    for file in os.listdir(AVATAR_PATH):
        if file.lower().endswith(".mp4"):
            key = normalize(file.replace(".mp4", ""))
            avatar_index[key] = os.path.join(AVATAR_PATH, file)
    return avatar_index

AVATAR_INDEX = build_avatar_index()

def get_available_sign_names():
    """
    Return sorted list of all available sign names from dataset.
    """
    names = []
    for key in AVATAR_INDEX.keys():
        names.append(key)
    return sorted(names)

def get_letter_video(char):
    """
    Return alphabet or digit video if available.
    Example: H -> H.mp4, 3 -> 3.mp4
    """
    key = normalize(char)
    return AVATAR_INDEX.get(key)

def tokenize_text(sentence):
    """
    Convert sentence to clean tokens.
    """
    words = sentence.lower().split()
    words = [w.strip(string.punctuation) for w in words]
    words = [w for w in words if w]
    return words

def apply_isl_gloss(words):
    """
    Remove common stop words for ISL-like gloss.
    """
    return [w for w in words if w not in STOP_WORDS]

def get_sentence_videos(sentence, enable_fallback=True):
    """
    Convert sentence into a list of matching avatar video paths.

    Returns:
        {
            "original_text": str,
            "gloss_words": list[str],
            "matched_items": list[dict],
            "matched_videos": list[str],
            "missing_words": list[str]
        }

    matched_items item format:
        {
            "type": "word" | "phrase" | "spelled",
            "token": original token/phrase,
            "videos": [video_paths]
        }
    """
    words = tokenize_text(sentence)
    gloss_words = apply_isl_gloss(words)

    matched_items = []
    matched_videos = []
    missing_words = []

    i = 0
    while i < len(gloss_words):
        word = gloss_words[i]

        # -----------------------------
        # 1) Try 2-word phrase match
        # -----------------------------
        if i < len(gloss_words) - 1:
            phrase = gloss_words[i] + gloss_words[i + 1]
            phrase_key = normalize(phrase)

            if phrase_key in AVATAR_INDEX:
                video_path = AVATAR_INDEX[phrase_key]
                matched_items.append({
                    "type": "phrase",
                    "token": f"{gloss_words[i]} {gloss_words[i+1]}",
                    "videos": [video_path]
                })
                matched_videos.append(video_path)
                i += 2
                continue

        # -----------------------------
        # 2) Try direct word match
        # -----------------------------
        word_key = normalize(word)
        if word_key in AVATAR_INDEX:
            video_path = AVATAR_INDEX[word_key]
            matched_items.append({
                "type": "word",
                "token": word,
                "videos": [video_path]
            })
            matched_videos.append(video_path)
            i += 1
            continue

        # -----------------------------
        # 3) Fallback: spell using letters/digits
        # -----------------------------
        spelled_videos = []
        if enable_fallback:
            for ch in word:
                ch_video = get_letter_video(ch)
                if ch_video:
                    spelled_videos.append(ch_video)
                else:
                    spelled_videos = []
                    break

        if spelled_videos:
            matched_items.append({
                "type": "spelled",
                "token": word,
                "videos": spelled_videos
            })
            matched_videos.extend(spelled_videos)
        else:
            missing_words.append(word)

        i += 1

    return {
        "original_text": sentence,
        "gloss_words": gloss_words,
        "matched_items": matched_items,
        "matched_videos": matched_videos,
        "missing_words": missing_words
    }


# Optional terminal compatibility
def play_sentence(sentence):
    result = get_sentence_videos(sentence, enable_fallback=True)

    print("\nInput sentence:", result["original_text"])
    print("ISL Gloss:", " ".join(result["gloss_words"]))

    if result["matched_items"]:
        print("\nMatched items:")
        for item in result["matched_items"]:
            print(f" - [{item['type']}] {item['token']} -> {len(item['videos'])} video(s)")

    if result["missing_words"]:
        print("\nNo avatar for:", ", ".join(result["missing_words"]))