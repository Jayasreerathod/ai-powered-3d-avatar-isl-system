import os

AVATAR_PATH = "datasets/INDIAN SIGN LANGUAGE ANIMATED VIDEOS"

def load_avatar_vocab():
    vocab = set()
    for f in os.listdir(AVATAR_PATH):
        name = os.path.splitext(f)[0].lower()
        vocab.add(name)
    return vocab
