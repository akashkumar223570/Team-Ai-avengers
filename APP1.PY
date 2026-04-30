import tkinter as tk
from tkinter import ttk
import threading
import anthropic
import queue

# ── Voice Libraries ───────────────────────────────────────────────
try:
    import speech_recognition as sr
    SPEECH_AVAILABLE = True
except ImportError:
    SPEECH_AVAILABLE = False

try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

# ─── Anthropic Client ─────────────────────────────────────────────
client = anthropic.Anthropic(api_key="YOUR_ANTHROPIC_API_KEY_HERE")

SYSTEM_PROMPT = """You are a specialized AI medical assistant for lung disease detection and respiratory health. ..."""

# ─── Colors, Fonts, Quick Questions ───────────────────────────────
BG_MAIN        = "#F4F7FB"
BG_CARD        = "#FFFFFF"
BG_HEADER      = "#0C447C"
BG_HEADER2     = "#185FA5"
BG_USER_BUBBLE = "#185FA5"
BG_BOT_BUBBLE  = "#EEF4FB"
BG_INPUT       = "#F0F4F8"
BG_CHIP        = "#E6F1FB"
BG_SEND        = "#185FA5"
BG_ONLINE      = "#5DCAA5"
BG_DISCLAIMER  = "#F8FAFB"
BG_MIC_IDLE    = "#E8F4E8"
BG_MIC_LISTEN  = "#FF4444"
BG_MIC_PROCESS = "#FF8C00"
BG_SPEAK_ACTIVE= "#5DCAA5"

FG_WHITE       = "#FFFFFF"
FG_HEADER_SUB  = "#A8C8E8"
FG_USER_TEXT   = "#FFFFFF"
FG_BOT_TEXT    = "#1A2A3A"
FG_SECONDARY   = "#5A7A9A"
FG_CHIP        = "#0C447C"
FG_DISCLAIMER  = "#8AABCA"
FG_TITLE       = "#0C2A4A"
FG_DESC        = "#4A6A8A"
FG_MIC_IDLE    = "#2E7D32"
FG_MIC_LISTEN  = "#FFFFFF"

FONT_TITLE     = ("Segoe UI", 16, "bold")
FONT_SUBTITLE  = ("Segoe UI", 10)
FONT_HEADER    = ("Segoe UI", 12, "bold")
FONT_HEADER_S  = ("Segoe UI", 9)
FONT_MSG       = ("Segoe UI", 11)
FONT_CHIP      = ("Segoe UI", 9)
FONT_INPUT     = ("Segoe UI", 11)
FONT_SMALL     = ("Segoe UI", 8)
FONT_FEAT      = ("Segoe UI", 9)
FONT_INTRO_BTN = ("Segoe UI", 11, "bold")
FONT_MIC       = ("Segoe UI", 9, "bold")
FONT_VOICE_LBL = ("Segoe UI", 8)

QUICK_QUESTIONS = [
    "What is COPD?",
    "Asthma symptoms",
    "Lung cancer signs",
    "How to diagnose?",
    "Prevention tips",
    "What is pneumonia?",
]

conversation_history = []

# ─── TTS Engine ───────────────────────────────────────────────────
class TTSEngine:
    def __init__(self):
        self.queue   = queue.Queue()
        self.running = True
        self.engine  = None
        self.speaking = False
        self._init_engine()
        self.thread = threading.Thread(target=self._worker, daemon=True)
        self.thread.start()

    def _init_engine(self):
        if not TTS_AVAILABLE:
            return
        try:
            self.engine = pyttsx3.init()
            self.engine.setProperty("rate", 165)
            self.engine.setProperty("volume", 0.95)
            voices = self.engine.getProperty("voices")
            for v in voices:
                if "english" in v.name.lower() or "en" in v.id.lower():
                    self.engine.setProperty("voice", v.id)
                    break
        except Exception:
            self.engine = None

    def speak(self, text):
        if self.engine:
            self.queue.put(text)

    def stop(self):
        if self.engine:
            try:
                self.engine.stop()
            except Exception:
                pass
        while not self.queue.empty():
            try:
                self.queue.get_nowait()
            except Exception:
                break

    def _worker(self):
        while self.running:
            try:
                text = self.queue.get(timeout=0.5)
                if self.engine:
                    self.speaking = True
                    self.engine.say(text)
                    self.engine.runAndWait()
                    self.speaking = False
            except queue.Empty:
                continue
            except Exception:
                self.speaking = False

# ─── Main Application ─────────────────────────────────────────────
class LungChatbotApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Lung Disease AI Chatbot  ·  Voice Edition")
        self.geometry("960x700")
        self.configure(bg=BG_MAIN)
        self.resizable(True, True)
        self.minsize(720, 580)

        self.chat_open      = False
        self.typing         = False
        self.listening      = False
        self.auto_speak     = tk.BooleanVar(value=True)
        self.voice_speed    = tk.IntVar(value=165)

        self.tts = TTSEngine()
        self.recognizer = sr.Recognizer() if SPEECH_AVAILABLE else None

        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        # ✅ Voice status initialization
        if SPEECH_AVAILABLE and TTS_AVAILABLE:
            self._set_voice_status("✅ AI Online · Voice Ready", "#2E7D32")
        elif SPEECH_AVAILABLE:
            self._set_voice_status("🎙 Voice Ready (No TTS)", "#2E7D32")
        elif TTS_AVAILABLE:
            self._set_voice_status("🔊 TTS Ready (No Mic)", "#2E7D32")
        else:
            self._set_voice_status("⚠ Voice N/A", "#E74C3C")

    def _on_close(self):
        self.tts.running = False
        self.destroy()

    # ✅ Added _build_ui method
    def _build_ui(self):
        self.left_panel = tk.Frame(self, bg=BG_MAIN)
        self.left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=24, pady=24)
        # Call intro card
        # (define _build_intro_card separately in class)
        # Example:
        # self._build_intro_card()

        self.right_panel = tk.Frame(self, bg=BG_MAIN, width=440)
        self.right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(0, 16), pady=16)
        self.right_panel.pack_propagate(False)
        # Call chat window
        # self._build_chat_window()
        # Call floating launcher
        # self._build_launcher()

    # ── Messages + Typing Indicator ────────────────────────────────
    def _send_message(self):
        text = self.user_input.get().strip()
        if not text:
            return
        self._add_message("user", text)
        self.user_input.delete(0, tk.END)

        self._add_typing_indicator()
        threading.Thread(target=self._process_ai_reply, args=(text,), daemon=True).start()

    def _process_ai_reply(self, text):
        try:
            response = client.messages.create(
                model="claude-3-opus-20240229",
                max_tokens=300,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": text}]
            )
            reply = response.content[0].text
        except Exception as e:
            reply = f"⚠ Error: {e}"

        self.after(0, self._remove_typing)
        self.after(0, lambda: self._add_message("bot", reply))

        if self.auto_speak.get():
            self.after(0, lambda: self._speak_text(reply))

# ─── Run App ──────────────────────────────────────────────────────
if __name__ == "__main__":
    app = LungChatbotApp()
    app.mainloop()
