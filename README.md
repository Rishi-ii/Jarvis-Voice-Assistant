# Jarvis Voice Assistant 🎙️

A local desktop voice assistant that blends a web-based **Eel GUI frontend** with a modular **Python backend**. It features speech recognition, conversational AI capabilities, and direct **Android device automation via ADB**.

![demo](FProject/www/assets/img/wallaper.jpeg)

### 📐 System Architecture
```mermaid
graph TD
    User([User]) -->|Voice Input| STT[SpeechRecognition / Google STT]
    STT -->|Transcribed Text| Core[command.py Parser]
    Core -->|Intents: Open Apps/Web| DB[(SQLite: jarvis.db)]
    Core -->|Intents: Call/SMS| ADB[ADB Shell Commands]
    Core -->|Other Queries| LLM[g4f API: GPT-4o-mini]
    DB -->|Exec Path / URL| OS[OS Run / Browser]
    ADB -->|Automate Actions| Phone[Android Device]
    LLM -->|Text Response| Speak[pyttsx3 SAPI5 TTS]
    Speak -->|Speech Output| User
    Speak -->|Update GUI| Eel[Eel WebSocket / Edge App]
```

### ✨ Features
*   **Modern Web UI**: Glassmorphic dashboard built using HTML/CSS/JS, served via Python Eel, and displayed as a borderless app window in Microsoft Edge.
*   **Keyless Hotword Activation**: A background thread listens for `"jarvis"` or `"alexa"` and simulates keys (`Win + J`) to focus the interface without conflict.
*   **Android Automation**: Initiates mobile calls (`adb shell am start -a android.intent.action.CALL`) and sends SMS messages by simulating touch inputs and text injections over ADB.
*   **Smart Fallback Chatbot**: Connects to a `gpt-4o-mini` client wrapper (`g4f`) to answer general inquiries.
*   **Database Mapping**: Uses a SQLite database (`jarvis.db`) to map command keywords to local executable files (e.g. Microsoft Word) or bookmarks.

### 🛠️ Tech Stack & Libraries
*   **Frontend**: HTML5, Vanilla CSS, JS, Eel WebSockets
*   **Voice STT/TTS**: `SpeechRecognition` (Google Web API), `pyttsx3` (Windows SAPI5)
*   **Automation**: `pyautogui`, `pywhatkit`, Android Debug Bridge (ADB)
*   **AI Integration**: `g4f` (GPT-4o-mini wrapper)
*   **Database**: SQLite

### 🚀 Getting Started
1.  Clone this repository.
2.  Install dependencies:
    ```bash
    pip install eel pyttsx3 SpeechRecognition pyautogui pywhatkit g4f PyAudio
    ```
    *Note: PyAudio requires C++ build tools on Windows. Alternatively, install pre-compiled wheels.*
3.  Connect your Android device with USB Debugging enabled, and run `FProject/device.bat` to configure ADB over TCP/IP (port 5555).
4.  Start the assistant:
    ```bash
    python FProject/run.py
    ```

### 🧠 Setup & Configuration TODOs
<!-- TODO: Add details about specific Python version requirements (e.g. Python 3.10) or requirements.txt UTF-16 file encoding bugs if you encountered them during setup. -->
*   **Picovoice Key**: Add a Picovoice access key in `config.py` if transitioning to Porcupine wake-word engines.
