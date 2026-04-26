# AI-Powered 3D Avatar System for Real-Time Multilingual Indian Sign Language Communication

A Major Project developed to enable inclusive and accessible communication between **Deaf/Signer** and **Non-Signer/Hearing** users through a real-time multilingual Indian Sign Language (ISL) communication system.

---

## 📌 Project Overview

This project presents a **bidirectional ISL communication system** that supports three major communication flows:

- **Sign-to-Text** – Converts supported live ISL hand gestures into readable text using webcam-based hand landmark recognition.
- **Text-to-Sign** – Converts typed text into ISL sign output using mapped sign videos / avatar-based playback.
- **Voice-to-Sign** – Converts spoken language into text, translates it when required, and generates ISL sign output.

The system supports **English, Hindi, and Telugu**, and is designed as a user-friendly **Streamlit-based dashboard** for real-time interaction.

---

## ✨ Key Features

- Real-time **Sign-to-Text** conversion using **MediaPipe** hand landmark detection
- **Text-to-Sign** conversion using word-level sign video mapping
- **Voice-to-Sign** conversion using speech recognition and multilingual translation
- Support for **English, Hindi, and Telugu**
- **Alphabet-based fallback** for unknown words in Text-to-Sign / Voice-to-Sign
- Modern and interactive **Streamlit dashboard**
- Simple and accessible interface for both **Deaf/Signer** and **Non-Signer/Hearing** users

---

## 🏗️ System Modules

### 1. Sign-to-Text
- Captures live webcam input
- Detects hand landmarks using **MediaPipe**
- Recognizes supported ISL signs using rule-based gesture logic
- Displays both **current prediction** and **stable recognized sign**

### 2. Text-to-Sign
- Accepts text input from the user
- Processes and normalizes the text
- Matches known words with available ISL sign videos
- Uses **alphabet fallback** for unknown words when direct sign videos are unavailable

### 3. Voice-to-Sign
- Accepts microphone input
- Converts speech into text using speech recognition
- Supports **English, Hindi, and Telugu**
- Translates input to English when needed
- Generates sign video output word-by-word

---

## 🧰 Technologies Used

- **Python**
- **Streamlit**
- **OpenCV**
- **MediaPipe**
- **NumPy**
- **SpeechRecognition**
- **Google Translate / Translation API**
- **ISL Sign Video Dataset**
- **Rule-Based Gesture Recognition**

---

## 💻 Software Requirements

- Python 3.9 or above
- Streamlit
- OpenCV
- MediaPipe
- NumPy
- SpeechRecognition
- Translation library (e.g., `googletrans`)
- Pygame / supported media playback library
- VS Code / PyCharm / any Python IDE

---

## 🖥️ Hardware Requirements

- Laptop / Desktop Computer
- Webcam
- Microphone
- Minimum **4 GB RAM** (Recommended: **8 GB or above**)
- Intel i3 / Ryzen 3 or above
- Stable internet connection (for speech recognition / translation services)

---

## 📂 Project Structure

```bash
majorproj/
│
├── integration/
│   ├── __init__.py
│   └── isl_system.py
│
├── sign_to_text/
│   ├── __init__.py
│   └── mediapipe_recognition.py
│
├── text_to_sign/
│   ├── __init__.py
│   ├── avatar_index.py
│   ├── play_avatar.py
│   ├── speech_to_text.py
│   ├── translator.py
│   └── word_mapper.py
│
├── utils/
│   ├── __init__.py
│   └── labels.py
│
├── datasets/
├── app.py
├── requirements.txt
├── README.md
└── .gitignore

```

## 🚀 How to Run the Project

### 1. Clone the repository:

```bash
git clone https://github.com/Jayasreerathod/ai-powered-3d-avatar-isl-system.git
cd ai-powered-3d-avatar-isl-system
```

### 2. Instatll dependencies:
```bash
pip install -r requirements.txt
```

### 3. Run the application:
```bash
streamlit run integration/isl_system.py
```
