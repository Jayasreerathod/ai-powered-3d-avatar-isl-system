import cv2
import mediapipe as mp
import math
import time
from collections import deque, Counter

mp_holistic = mp.solutions.holistic
mp_draw = mp.solutions.drawing_utils


# ==========================================================
# BASIC UTILS
# ==========================================================
def dist(a, b):
    return math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2)


def finger_extended(tip, pip, wrist):
    """
    Finger considered extended if fingertip is farther from wrist than PIP joint.
    """
    return dist(tip, wrist) > dist(pip, wrist)


def thumb_extended(hand_lm, is_right):
    """
    Thumb extension check using x-axis direction.
    Works reasonably well for mirrored webcam frames.
    """
    tip = hand_lm[4]
    ip = hand_lm[3]
    mcp = hand_lm[2]

    if is_right:
        return tip.x < ip.x < mcp.x
    else:
        return tip.x > ip.x > mcp.x


def extract_hand(lm, is_right=False):
    wrist = lm[0]
    palm_scale = dist(lm[0], lm[9]) + 1e-6  # normalization factor

    fingers = {
        "thumb": thumb_extended(lm, is_right),
        "index": finger_extended(lm[8], lm[6], wrist),
        "middle": finger_extended(lm[12], lm[10], wrist),
        "ring": finger_extended(lm[16], lm[14], wrist),
        "pinky": finger_extended(lm[20], lm[18], wrist)
    }

    return {
        "open": sum(fingers.values()),
        "fingers": fingers,
        "wrist": wrist,
        "thumb_tip": lm[4],
        "index_tip": lm[8],
        "middle_tip": lm[12],
        "ring_tip": lm[16],
        "pinky_tip": lm[20],
        "middle_mcp": lm[9],
        "scale": palm_scale
    }


# ==========================================================
# CLASSIFICATION (BALANCED FINAL VERSION)
# ==========================================================
def classify(left, right):
    """
    Supported signs:
    hello, four, no, you, peace, three, yes, ok, love, call, rock, together, family
    """
    scores = {}

    # Prefer right hand if visible, else left
    hand = right or left

    # ------------------------------------------------------
    # TWO-HAND GESTURES FIRST
    # ------------------------------------------------------
    if left and right:
        wrist_dist = dist(left["wrist"], right["wrist"])

        # Both hands open and close together
        if left["open"] >= 4 and right["open"] >= 4:
            if wrist_dist < 0.14:
                scores["family"] = 0.97
            elif wrist_dist < 0.24:
                scores["together"] = 0.93

    # ------------------------------------------------------
    # SINGLE-HAND GESTURES
    # ------------------------------------------------------
    if hand:
        f = hand["fingers"]
        o = hand["open"]
        s = hand["scale"]

        thumb = f["thumb"]
        index = f["index"]
        middle = f["middle"]
        ring = f["ring"]
        pinky = f["pinky"]

        thumb_tip = hand["thumb_tip"]
        index_tip = hand["index_tip"]
        wrist = hand["wrist"]

        thumb_index_ratio = dist(thumb_tip, index_tip) / s
        thumb_to_wrist = dist(thumb_tip, wrist) / s

        # ==================================================
        # DISTINCT GESTURES FIRST
        # ==================================================

        # OK -> thumb touching index
        if thumb_index_ratio < 0.30:
            if middle or ring or pinky:
                scores["ok"] = max(scores.get("ok", 0), 0.97)
            else:
                scores["ok"] = max(scores.get("ok", 0), 0.92)

        # LOVE -> thumb + index + pinky
        if thumb and index and not middle and not ring and pinky:
            scores["love"] = max(scores.get("love", 0), 0.96)

        # CALL -> thumb + pinky only
        if thumb and not index and not middle and not ring and pinky:
            scores["call"] = max(scores.get("call", 0), 0.96)

        # ROCK -> index + pinky only
        if not thumb and index and not middle and not ring and pinky:
            scores["rock"] = max(scores.get("rock", 0), 0.96)

        # YES -> thumb only
        if thumb and not index and not middle and not ring and not pinky:
            scores["yes"] = max(scores.get("yes", 0), 0.95)

        # ==================================================
        # COUNT / POSE GESTURES
        # ==================================================

        # HELLO -> full open palm (highest priority)
        if o == 5:
            scores["hello"] = max(scores.get("hello", 0), 0.98)

        # HELLO fallback:
        # If thumb is misread but 4 fingers are open, still allow hello
        if index and middle and ring and pinky and not thumb:
            # likely hello misread as four
            if thumb_index_ratio < 0.52 or thumb_to_wrist >= 0.88:
                scores["hello"] = max(scores.get("hello", 0), 0.95)

        # FOUR -> 4 fingers open, thumb more clearly folded
        # softer than strict version, but still below hello priority
        if index and middle and ring and pinky and not thumb:
            if thumb_to_wrist < 1.05 and thumb_index_ratio > 0.38:
                scores["four"] = max(scores.get("four", 0), 0.86)

        # NO -> fist
        if o == 0:
            scores["no"] = max(scores.get("no", 0), 0.95)

        # YOU -> index only
        if index and not thumb and not middle and not ring and not pinky:
            scores["you"] = max(scores.get("you", 0), 0.95)

        # PEACE -> index + middle only
        if index and middle and not thumb and not ring and not pinky:
            scores["peace"] = max(scores.get("peace", 0), 0.94)

        # THREE -> index + middle + ring only
        if index and middle and ring and not thumb and not pinky:
            scores["three"] = max(scores.get("three", 0), 0.93)

    if not scores:
        return None, 0.0

    best = max(scores, key=scores.get)
    return best, scores[best]


# ==========================================================
# MAIN RECOGNITION LOOP (BALANCED FINAL)
# ==========================================================
def recognize_sign():
    cap = cv2.VideoCapture(0)

    # Frame-based smoothing
    buffer = deque(maxlen=24)
    conf_buffer = deque(maxlen=24)

    # Time-based hold logic
    candidate_word = None
    candidate_start = None
    stable_word = None

    # Cooldown after stable detection
    lock_until = 0

    # Balanced tuning values (better for your webcam)
    HOLD_SECONDS = 0.5
    COOLDOWN_SECONDS = 0.8
    MIN_BUFFER_MATCH = 8
    MIN_CURRENT_CONF = 0.80

    with mp_holistic.Holistic(
        min_detection_confidence=0.70,
        min_tracking_confidence=0.70
    ) as holistic:

        print("\n=== ISL Recognition (Balanced Final Mode) ===")
        print("SPACE = confirm stable sign | ESC = exit")

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            now = time.time()

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            res = holistic.process(rgb)

            left = right = None

            if res.left_hand_landmarks:
                left = extract_hand(res.left_hand_landmarks.landmark, is_right=False)
                mp_draw.draw_landmarks(
                    frame, res.left_hand_landmarks, mp_holistic.HAND_CONNECTIONS
                )

            if res.right_hand_landmarks:
                right = extract_hand(res.right_hand_landmarks.landmark, is_right=True)
                mp_draw.draw_landmarks(
                    frame, res.right_hand_landmarks, mp_holistic.HAND_CONNECTIONS
                )

            word, conf = classify(left, right)

            # Only show current if confidence is decent
            display_word = word if conf >= MIN_CURRENT_CONF else None

            buffer.append(word)
            conf_buffer.append(conf)

            # ------------------------------------------------------
            # BUFFER-BASED CANDIDATE
            # ------------------------------------------------------
            buffer_candidate = None

            valid_words = [w for w in buffer if w is not None]
            if valid_words:
                most_common_word, count = Counter(valid_words).most_common(1)[0]

                if count >= max(MIN_BUFFER_MATCH, int(len(buffer) * 0.50)):
                    buffer_candidate = most_common_word

            # ------------------------------------------------------
            # TIME-BASED HOLD + COOLDOWN
            # ------------------------------------------------------
            current_display = display_word

            if now < lock_until:
                # During cooldown, keep stable label visible
                current_display = stable_word if stable_word else display_word
            else:
                if buffer_candidate:
                    if candidate_word != buffer_candidate:
                        candidate_word = buffer_candidate
                        candidate_start = now
                    else:
                        if candidate_start and (now - candidate_start >= HOLD_SECONDS):
                            stable_word = candidate_word
                            lock_until = now + COOLDOWN_SECONDS
                else:
                    candidate_word = None
                    candidate_start = None

            # ------------------------------------------------------
            # CLEAN OVERLAY (only Current + Stable)
            # ------------------------------------------------------
            cv2.rectangle(frame, (12, 12), (520, 110), (245, 245, 245), -1)

            # Current
            if current_display:
                cv2.putText(
                    frame,
                    f"Current: {current_display}",
                    (24, 48),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (0, 120, 255),
                    2
                )
            else:
                cv2.putText(
                    frame,
                    "Current: ---",
                    (24, 48),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (120, 120, 120),
                    2
                )

            # Stable
            if stable_word:
                cv2.putText(
                    frame,
                    f"Stable: {stable_word}",
                    (24, 88),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (0, 170, 0),
                    2
                )
            else:
                cv2.putText(
                    frame,
                    "Stable: ---",
                    (24, 88),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (120, 120, 120),
                    2
                )

            cv2.imshow("ISL Recognition", frame)

            key = cv2.waitKey(1) & 0xFF

            # SPACE = confirm only if stable sign exists
            if key == 32 and stable_word:
                cap.release()
                cv2.destroyAllWindows()
                return stable_word

            if key == 27:
                break

    cap.release()
    cv2.destroyAllWindows()
    return None