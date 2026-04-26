import os
import streamlit as st

from sign_to_text.mediapipe_recognition import recognize_sign
from text_to_sign.speech_to_text import get_voice_input
from text_to_sign.translator import translate_to_english
from text_to_sign.play_avatar import get_sentence_videos

# ==========================================================
# PAGE CONFIG
# ==========================================================
st.set_page_config(
    page_title="ISL Communication System",
    page_icon="🤟",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================================
# SESSION STATE
# ==========================================================
if "role" not in st.session_state:
    st.session_state.role = "Deaf / Signer"

if "input_mode" not in st.session_state:
    st.session_state.input_mode = "Text to Sign"

# ==========================================================
# CUSTOM CSS (FINAL MODERN UI)
# ==========================================================
st.markdown("""
<style>
html, body, [data-testid="stAppViewContainer"], .stApp {
    background:
        radial-gradient(circle at 12% 18%, rgba(59,130,246,0.10), transparent 22%),
        radial-gradient(circle at 88% 10%, rgba(147,197,253,0.12), transparent 18%),
        radial-gradient(circle at 20% 85%, rgba(96,165,250,0.08), transparent 20%),
        linear-gradient(180deg, #f7fbff 0%, #edf4ff 100%) !important;
    color: #102a43 !important;
}

.block-container {
    padding-top: 1.2rem;
    padding-bottom: 2rem;
    max-width: 1280px;
}

header[data-testid="stHeader"] {
    background: transparent !important;
}

/* Sidebar */
section[data-testid="stSidebar"] > div {
    background: linear-gradient(180deg, #0f172a 0%, #172036 100%) !important;
}
section[data-testid="stSidebar"] * {
    color: #f8fafc !important;
}

/* Hero */
.hero-shell {
    background: rgba(255, 255, 255, 0.88);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(210, 226, 244, 0.95);
    border-radius: 28px;
    padding: 1.8rem 1.5rem 1.4rem 1.5rem;
    box-shadow: 0 18px 42px rgba(15, 39, 68, 0.08);
    margin-bottom: 1.35rem;
}

.main-title {
    font-size: 3rem;
    font-weight: 800;
    line-height: 1.14;
    text-align: center;
    color: #102a43 !important;
    letter-spacing: -0.03em;
    margin-bottom: 0.35rem;
}

.sub-title {
    font-size: 1.08rem;
    color: #486581 !important;
    text-align: center;
    line-height: 1.7;
    max-width: 980px;
    margin: 0 auto 1rem auto;
}

.hero-badges {
    display: flex;
    justify-content: center;
    gap: 0.7rem;
    flex-wrap: wrap;
    margin-top: 0.5rem;
}

.hero-badge {
    background: linear-gradient(180deg, #f3f8ff 0%, #eaf3ff 100%);
    color: #1d4f82 !important;
    border: 1px solid #d6e8fb;
    border-radius: 999px;
    padding: 0.45rem 0.9rem;
    font-size: 0.92rem;
    font-weight: 700;
    box-shadow: 0 4px 12px rgba(29, 79, 130, 0.05);
}

/* Section title */
.section-title {
    font-size: 1.35rem;
    font-weight: 800;
    color: #173a5e !important;
    margin-top: 0.2rem;
    margin-bottom: 0.85rem;
}

/* Glass card */
.glass-card {
    background: rgba(255, 255, 255, 0.92);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(214, 228, 242, 0.95);
    border-radius: 24px;
    padding: 1.2rem 1.25rem;
    box-shadow: 0 10px 28px rgba(16, 60, 104, 0.08);
    margin-bottom: 1rem;
    color: #102a43 !important;
}

.glass-card h1, .glass-card h2, .glass-card h3, .glass-card h4,
.glass-card h5, .glass-card h6, .glass-card p, .glass-card li,
.glass-card span, .glass-card div, .glass-card strong {
    color: #102a43 !important;
}

/* Select cards */
.select-card {
    background: rgba(255, 255, 255, 0.94);
    border: 1px solid #d9e7f5;
    border-radius: 24px;
    padding: 1.35rem 1.2rem;
    min-height: 220px;
    height: 220px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    box-shadow: 0 10px 24px rgba(15, 39, 68, 0.06);
    color: #102a43 !important;
}

.select-card h3, .select-card p, .select-card div {
    color: #102a43 !important;
}

.select-card-icon {
    font-size: 2.25rem;
    margin-bottom: 0.55rem;
    line-height: 1;
}

.select-card-title {
    font-size: 1.22rem;
    font-weight: 800;
    margin-bottom: 0.45rem;
    color: #102a43 !important;
}

.select-card-desc {
    font-size: 0.98rem;
    line-height: 1.6;
    color: #334e68 !important;
    max-width: 90%;
}

.selected-card {
    border: 2px solid #3b82f6 !important;
    background: linear-gradient(180deg, #f4f9ff 0%, #edf5ff 100%) !important;
    box-shadow: 0 14px 30px rgba(59, 130, 246, 0.14);
}

/* Mode banner */
.mode-banner {
    background: linear-gradient(90deg, #e8f4ff 0%, #f5faff 100%);
    border: 1px solid #cfe5fb;
    border-radius: 18px;
    padding: 0.95rem 1rem;
    color: #13466d !important;
    font-weight: 800;
    margin-bottom: 1rem;
    box-shadow: 0 6px 16px rgba(19, 70, 109, 0.05);
}

/* Buttons */
.stButton > button {
    width: 100%;
    border-radius: 16px !important;
    font-weight: 700 !important;
    padding-top: 0.68rem !important;
    padding-bottom: 0.68rem !important;
    border: 1px solid #d8e4f0 !important;
    background: linear-gradient(180deg, #ffffff 0%, #f7fbff 100%) !important;
    color: #173a5e !important;
    box-shadow: 0 8px 18px rgba(15, 39, 68, 0.06) !important;
}

.stButton > button:hover {
    border: 1px solid #bfd7f3 !important;
    background: linear-gradient(180deg, #f8fbff 0%, #eef6ff 100%) !important;
    color: #123a63 !important;
}

div.stButton > button[kind="primary"] {
    background: linear-gradient(180deg, #1d4ed8 0%, #2563eb 100%) !important;
    color: white !important;
    border: none !important;
}

/* Inputs */
label, .stCheckbox label, .stRadio label, .stSelectbox label, .stTextArea label {
    color: #173a5e !important;
    font-weight: 700 !important;
}

div[data-baseweb="select"] > div {
    background: rgba(255,255,255,0.97) !important;
    color: #102a43 !important;
    border-radius: 14px !important;
    border: 1px solid #d6e4f2 !important;
}

div[data-baseweb="select"] span {
    color: #102a43 !important;
}

div[data-baseweb="select"] svg {
    fill: #173a5e !important;
    color: #173a5e !important;
}

div[role="listbox"] {
    background: #ffffff !important;
    color: #102a43 !important;
    border: 1px solid #d6e4f2 !important;
    border-radius: 12px !important;
}

div[role="option"] {
    background: #ffffff !important;
    color: #102a43 !important;
}

div[data-testid="stTextArea"] textarea {
    background: rgba(255,255,255,0.97) !important;
    color: #102a43 !important;
    border-radius: 16px !important;
    border: 1px solid #d6e4f2 !important;
}

div[data-testid="stTextArea"] textarea::placeholder {
    color: #6b7f94 !important;
}

input[type="checkbox"] {
    accent-color: #3b82f6 !important;
}

[data-testid="stMarkdownContainer"] svg,
[data-testid="stSelectbox"] svg,
[data-testid="stExpander"] svg {
    fill: #173a5e !important;
    color: #173a5e !important;
}

details {
    background: rgba(255,255,255,0.90) !important;
    border-radius: 16px !important;
    border: 1px solid #d6e4f2 !important;
    padding: 0.2rem 0.6rem !important;
}

details summary, details summary * {
    color: #173a5e !important;
    font-weight: 700 !important;
}

[data-testid="stCaptionContainer"] {
    color: #486581 !important;
}

[data-testid="stAlertContainer"] * {
    color: inherit !important;
}
</style>
""", unsafe_allow_html=True)

# ==========================================================
# HELPERS
# ==========================================================
def display_video_file(video_path, label=None):
    if os.path.exists(video_path):
        if label:
            st.markdown(f"**{label}**")
        with open(video_path, "rb") as f:
            st.video(f.read())
    else:
        st.error(f"Video file not found: {video_path}")

def display_sentence_result(result):
    st.success("Conversion completed successfully.")

    st.markdown(f"**Original Input:** {result['original_text']}")
    gloss = " ".join(result["gloss_words"]) if result["gloss_words"] else "(empty after filtering)"
    st.markdown(f"**ISL Gloss:** {gloss}")

    if result["missing_words"]:
        st.warning(f"⚠ No sign or spelling fallback available for: {', '.join(result['missing_words'])}")

    if not result["matched_items"]:
        st.error("No matching sign videos found for the input.")
        return

    st.markdown("### 🎬 Sign Output Sequence")

    for idx, item in enumerate(result["matched_items"], start=1):
        token = item["token"]
        item_type = item["type"]

        if item_type == "phrase":
            st.info(f"Step {idx}: Phrase match → **{token}**")
        elif item_type == "word":
            st.info(f"Step {idx}: Word match → **{token}**")
        elif item_type == "spelled":
            st.info(f"Step {idx}: Alphabet fallback → **{token}**")
        else:
            st.info(f"Step {idx}: **{token}**")

        for j, video_path in enumerate(item["videos"], start=1):
            filename = os.path.basename(video_path)
            display_video_file(video_path, label=f"Video {j}: `{filename}`")

def process_text_to_sign(input_text):
    if not input_text or not input_text.strip():
        st.warning("Please enter some text.")
        return

    result = get_sentence_videos(input_text, enable_fallback=True)
    display_sentence_result(result)

# ==========================================================
# SIDEBAR
# ==========================================================
with st.sidebar:
    st.header("📌 Project Dashboard")
    st.write("### Available System Modes")
    st.write("1. Deaf / Signer → Sign to Text")
    st.write("2. Non-Signer → Text to Sign")
    st.write("3. Non-Signer → Voice to Sign")

# ==========================================================
# HERO SECTION
# ==========================================================
st.markdown("""
<div class="hero-shell">
    <div class="main-title">AI-Powered 3D Avatar System for Real-Time Multilingual Indian Sign Language Communication</div>
    <div class="sub-title">
        A modern bidirectional communication interface for Deaf/Signer and Non-Signer users using
        sign recognition, text/speech processing, and ISL animated video rendering.
    </div>
    <div class="hero-badges">
        <div class="hero-badge">🤟 Sign → Text</div>
        <div class="hero-badge">⌨️ Text → Sign</div>
        <div class="hero-badge">🎤 Voice → Sign</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ==========================================================
# ROLE SELECTION
# ==========================================================
st.markdown('<div class="section-title">👥 Select User Type</div>', unsafe_allow_html=True)

role_col1, role_col2 = st.columns(2, gap="large")

with role_col1:
    role_class = "select-card selected-card" if st.session_state.role == "Deaf / Signer" else "select-card"
    st.markdown(f"""
    <div class="{role_class}">
        <div class="select-card-icon">🤟</div>
        <div class="select-card-title">Deaf / Signer</div>
        <div class="select-card-desc">
            Use webcam-based hand sign recognition and convert supported gestures into readable text.
        </div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Choose Deaf / Signer", key="role_deaf", use_container_width=True):
        st.session_state.role = "Deaf / Signer"
        st.rerun()

with role_col2:
    role_class = "select-card selected-card" if st.session_state.role == "Non-Signer / Hearing Person" else "select-card"
    st.markdown(f"""
    <div class="{role_class}">
        <div class="select-card-icon">🗣️</div>
        <div class="select-card-title">Non-Signer / Hearing Person</div>
        <div class="select-card-desc">
            Use text or speech input and convert it into ISL animated sign videos.
        </div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("Choose Non-Signer / Hearing Person", key="role_non_signer", use_container_width=True):
        st.session_state.role = "Non-Signer / Hearing Person"
        st.rerun()

st.write("")

# ==========================================================
# DEAF / SIGNER MODE
# ==========================================================

if st.session_state.role == "Deaf / Signer":
    st.markdown('<div class="mode-banner">🤟 Deaf / Signer Mode • Sign → Text</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([2, 1], gap="large")

    with col1:
        st.markdown("""
        <div class="glass-card">
            <h3>📷 Sign Recognition</h3>
            <p>
                Open the webcam window and perform a supported sign gesture.
                The system uses MediaPipe landmark-based rule recognition to convert the gesture into text.
            </p>
        </div>
        """, unsafe_allow_html=True)

        preview_choice = st.selectbox(
            "Show sign video after recognition?",
            options=["Yes", "No"],
            index=0
        )
        show_sign_video = preview_choice == "Yes"

        if st.button("▶ Start Sign Recognition", key="start_sign", use_container_width=True, type="primary"):
            st.info("Webcam window will open. Hold the sign steady for 1–2 seconds. Press SPACE to confirm. Press ESC to cancel.")

            recognized_word = recognize_sign()

            if recognized_word:
                st.success(f"Recognized Sign: {recognized_word}")
                st.markdown(f"### 📝 Output Text: `{recognized_word}`")

                if show_sign_video:
                    result = get_sentence_videos(recognized_word, enable_fallback=True)
                    display_sentence_result(result)
            else:
                st.warning("No sign recognized or recognition was cancelled.")

    with col2:
        st.markdown("""
        <div class="glass-card">
            <h3>ℹ Instructions</h3>
            <ul>
                <li>Allow webcam access</li>
                <li>Keep your hand centered</li>
                <li>Hold the sign steady for 1–2 seconds</li>
                <li>Use good lighting</li>
                <li>Press <b>SPACE</b> to confirm</li>
                <li>Press <b>ESC</b> to exit</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

# ==========================================================
# NON-SIGNER / HEARING PERSON MODE
# ==========================================================
else:
    st.markdown('<div class="mode-banner">🗣️ Non-Signer / Hearing Person Mode • Text / Voice → Sign</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-title">⚙️ Choose Input Method</div>', unsafe_allow_html=True)

    mode_col1, mode_col2 = st.columns(2, gap="large")

    with mode_col1:
        mode_class = "select-card selected-card" if st.session_state.input_mode == "Text to Sign" else "select-card"
        st.markdown(f"""
        <div class="{mode_class}">
            <div class="select-card-icon">⌨️</div>
            <div class="select-card-title">Text to Sign</div>
            <div class="select-card-desc">
                Type a sentence manually and convert it into ISL animated sign output.
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Use Text to Sign", key="mode_text", use_container_width=True):
            st.session_state.input_mode = "Text to Sign"
            st.rerun()

    with mode_col2:
        mode_class = "select-card selected-card" if st.session_state.input_mode == "Voice to Sign" else "select-card"
        st.markdown(f"""
        <div class="{mode_class}">
            <div class="select-card-icon">🎤</div>
            <div class="select-card-title">Voice to Sign</div>
            <div class="select-card-desc">
                Speak in English, Hindi, or Telugu and convert speech into sign animation videos.
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Use Voice to Sign", key="mode_voice", use_container_width=True):
            st.session_state.input_mode = "Voice to Sign"
            st.rerun()

    st.write("")

    # ------------------------------------------------------
    # TEXT TO SIGN
    # ------------------------------------------------------
    if st.session_state.input_mode == "Text to Sign":
        st.markdown("""
        <div class="glass-card">
            <h3>⌨️ Text to Sign Conversion</h3>
            <p>Enter text in English (recommended). Unknown words automatically use alphabet fallback when possible.</p>
        </div>
        """, unsafe_allow_html=True)

        input_text = st.text_area(
            "Enter sentence to convert:",
            placeholder="Examples: thank you / i love my family / you work together / beautiful day"
        )

        if st.button("🔄 Convert Text to Sign", key="convert_text", use_container_width=True, type="primary"):
            process_text_to_sign(input_text)

    # ------------------------------------------------------
    # VOICE TO SIGN
    # ------------------------------------------------------
    else:
        st.markdown("""
        <div class="glass-card">
            <h3>🎤 Voice to Sign Conversion</h3>
            <p>Speak in English, Hindi, or Telugu. The system recognizes speech, translates to English if needed, and renders ISL sign videos.</p>
        </div>
        """, unsafe_allow_html=True)

        voice_lang = st.selectbox(
            "Select voice input language:",
            options=["en", "hi", "te"],
            format_func=lambda x: {"en": "English", "hi": "Hindi", "te": "Telugu"}[x]
        )

        st.caption("When you click the button, speak clearly into the microphone.")

        if st.button("🎙 Start Voice Input", key="voice_input", use_container_width=True, type="primary"):
            st.info("Listening... please speak clearly into the microphone.")

            try:
                text, lang = get_voice_input(voice_lang)

                if text:
                    st.success("Speech captured successfully.")
                    st.markdown(f"**Recognized Speech:** {text}")
                    st.markdown(f"**Selected Language:** { {'en':'English','hi':'Hindi','te':'Telugu'}.get(lang, lang) }")

                    english_text = translate_to_english(text, lang)

                    st.markdown(f"**Translated / Final English Text:** {english_text}")

                    result = get_sentence_videos(english_text, enable_fallback=True)
                    display_sentence_result(result)
                else:
                    st.warning("No speech detected or speech could not be recognized.")

            except Exception as e:
                st.error(f"Voice input failed: {e}")

# ==========================================================
# FOOTER
# ==========================================================
st.write("---")
st.caption("Final Major Project Demo • ISL Communication using Sign Recognition + Animated Sign Video Rendering")