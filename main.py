
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import urllib.parse
import urllib.request
import json
import tempfile
import os

from deep_translator import GoogleTranslator
from gtts import gTTS
import pygame

import urllib.parse
import urllib.request
import json
import html
# Available Languages
LANGUAGES = {
    "English": "en",
    "Hindi": "hi",
    "French": "fr",
    "Spanish": "es",
    "German": "de",
    "Tamil": "ta",
    "Telugu": "te",
    "Bengali": "bn",
    "Japanese": "ja",
    "Chinese": "zh",
    "Arabic": "ar",
    "Russian": "ru"
}

# gTTS language codes
TTS_LANGUAGES = {
    "Chinese": "zh-CN"
}


class TranslationApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Language Translation Tool")
        self.root.geometry("850x650")
        self.root.minsize(650, 550)
        self.root.configure(bg="#f3f6fc")

        self.audio_file = None

        self.setup_style()
        self.create_widgets()

    # Configure Style
    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "TCombobox",
            padding=8,
            fieldbackground="white",
            background="white"
        )

        style.configure(
            "Translate.TButton",
            font=("Arial", 11, "bold"),
            padding=12,
            background="#315ee7",
            foreground="white"
        )

    # Create GUI
    def create_widgets(self):

        header = tk.Frame(self.root, bg="#f3f6fc")
        header.pack(fill="x", pady=(28, 18))

        tk.Label(
            header,
            text="LANGUAGE TRANSLATION TOOL",
            font=("Arial", 11, "bold"),
            fg="#315ee7",
            bg="#f3f6fc"
        ).pack()

        tk.Label(
            header,
            text="Break Language Barriers",
            font=("Arial", 25, "bold"),
            fg="#182230",
            bg="#f3f6fc"
        ).pack(pady=8)

        tk.Label(
            header,
            text="Enter text and translate into your preferred language",
            font=("Arial", 11),
            fg="#687386",
            bg="#f3f6fc"
        ).pack()

        # Main Card
        card = tk.Frame(
            self.root,
            bg="white",
            padx=22,
            pady=22
        )

        card.pack(
            fill="both",
            expand=True,
            padx=28,
            pady=(0, 20)
        )

        # Language Selection
        language_frame = tk.Frame(card, bg="white")
        language_frame.pack(fill="x", pady=(0, 18))

        # Source Language
        source_frame = tk.Frame(language_frame, bg="white")
        source_frame.pack(side="left", fill="x", expand=True)

        tk.Label(
            source_frame,
            text="Translate From",
            bg="white",
            font=("Arial", 10, "bold")
        ).pack(anchor="w")

        self.source_var = tk.StringVar(value="English")

        self.source_box = ttk.Combobox(
            source_frame,
            textvariable=self.source_var,
            values=list(LANGUAGES.keys()),
            state="readonly"
        )

        self.source_box.pack(fill="x", pady=7)

        # Swap Button
        self.swap_button = tk.Button(
            language_frame,
            text="⇄",
            command=self.swap_languages,
            font=("Arial", 18),
            fg="#315ee7",
            bg="white",
            relief="flat",
            cursor="hand2"
        )

        self.swap_button.pack(
            side="left",
            padx=12,
            pady=(17, 0)
        )

        # Target Language
        target_frame = tk.Frame(language_frame, bg="white")
        target_frame.pack(side="left", fill="x", expand=True)

        tk.Label(
            target_frame,
            text="Translate To",
            bg="white",
            font=("Arial", 10, "bold")
        ).pack(anchor="w")

        self.target_var = tk.StringVar(value="Hindi")

        self.target_box = ttk.Combobox(
            target_frame,
            textvariable=self.target_var,
            values=list(LANGUAGES.keys()),
            state="readonly"
        )

        self.target_box.pack(fill="x", pady=7)

        # Text Areas
        text_frame = tk.Frame(card, bg="white")
        text_frame.pack(fill="both", expand=True)

        # Input Frame
        input_frame = tk.Frame(
            text_frame,
            bg="#fbfcff",
            padx=12,
            pady=10
        )

        input_frame.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 7)
        )

        tk.Label(
            input_frame,
            text="Your Text",
            bg="#fbfcff",
            font=("Arial", 10, "bold")
        ).pack(anchor="w")

        self.input_text = tk.Text(
            input_frame,
            height=10,
            wrap="word",
            font=("Arial", 11),
            bd=0,
            padx=8,
            pady=8,
            bg="#fbfcff"
        )

        self.input_text.pack(fill="both", expand=True)

        self.input_text.bind(
            "<KeyRelease>",
            self.update_counter
        )

        self.counter = tk.Label(
            input_frame,
            text="0 / 500",
            bg="#fbfcff",
            fg="#929bad"
        )

        self.counter.pack(anchor="e")

        tk.Button(
            input_frame,
            text="Clear",
            command=self.clear_text,
            bg="#fbfcff",
            fg="#315ee7",
            relief="flat"
        ).pack(anchor="w")

        # Output Frame
        output_frame = tk.Frame(
            text_frame,
            bg="#fbfcff",
            padx=12,
            pady=10
        )

        output_frame.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(7, 0)
        )

        tk.Label(
            output_frame,
            text="Translated Text",
            bg="#fbfcff",
            font=("Arial", 10, "bold")
        ).pack(anchor="w")

        self.output_text = tk.Text(
            output_frame,
            height=10,
            wrap="word",
            font=("Arial", 11),
            bd=0,
            padx=8,
            pady=8,
            bg="#fbfcff",
            state="disabled"
        )

        self.output_text.pack(fill="both", expand=True)

        # Copy and Listen Buttons
        button_frame = tk.Frame(output_frame, bg="#fbfcff")
        button_frame.pack(fill="x")

        tk.Button(
            button_frame,
            text="Copy",
            command=self.copy_translation,
            fg="#315ee7",
            bg="#fbfcff",
            relief="flat"
        ).pack(side="left")

        tk.Button(
            button_frame,
            text="Listen",
            command=self.speak_translation,
            fg="#315ee7",
            bg="#fbfcff",
            relief="flat"
        ).pack(side="left", padx=12)

        # Translate Button
        self.translate_button = ttk.Button(
            card,
            text="Translate Text",
            style="Translate.TButton",
            command=self.start_translation
        )

        self.translate_button.pack(
            fill="x",
            pady=(18, 0)
        )

        # Status Label
        self.status_label = tk.Label(
            card,
            text="Ready to translate",
            bg="white",
            fg="#687386",
            font=("Arial", 9)
        )

        self.status_label.pack(pady=10)

    # Character Counter
    def update_counter(self, event=None):
        text = self.input_text.get("1.0", "end-1c")

        self.counter.config(
            text=f"{len(text)} / 500"
        )

    # Swap Languages
    def swap_languages(self):
        source = self.source_var.get()
        target = self.target_var.get()

        self.source_var.set(target)
        self.target_var.set(source)

    # Clear Text
    def clear_text(self):
        self.input_text.delete("1.0", "end")

        self.output_text.config(state="normal")
        self.output_text.delete("1.0", "end")
        self.output_text.config(state="disabled")

        self.counter.config(text="0 / 500")

        self.status_label.config(text="Text cleared")

    # Start Translation
    def start_translation(self):
        text = self.input_text.get(
            "1.0", "end-1c"
        ).strip()

        source = self.source_var.get()
        target = self.target_var.get()

        if not text:
            messagebox.showwarning(
                "Warning",
                "Please enter some text first."
            )
            return

        if len(text) > 500:
            messagebox.showwarning(
                "Warning",
                "Maximum 500 characters allowed."
            )
            return

        if source == target:
            messagebox.showwarning(
                "Warning",
                "Please select different languages."
            )
            return

        self.translate_button.config(state="disabled")

        self.status_label.config(
            text="Translating... Please wait."
        )

        thread = threading.Thread(
            target=self.translate_text,
            args=(
                text,
                LANGUAGES[source],
                LANGUAGES[target]
            ),
            daemon=True
        )

        thread.start()

    # Google Translation
  
    # Google Translator with MyMemory Backup
    def translate_text(self, text, source_code, target_code):

        try:
            # Try Google Translator first
            translated = GoogleTranslator(
                source=source_code,
                target=target_code
            ).translate(text)

            if translated:
                self.root.after(
                    0,
                    self.translation_success,
                    translated
                )
                return

        except Exception as google_error:
            print("Google Translator Error:", google_error)

        # Backup Translation API
        try:
            params = urllib.parse.urlencode({
                "q": text,
                "langpair": source_code + "|" + target_code
            })

            url = (
                "https://api.mymemory.translated.net/get?"
                + params
            )

            request = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "LanguageTranslationTool/1.0"
                }
            )

            with urllib.request.urlopen(
                request,
                timeout=20
            ) as response:

                data = json.loads(
                    response.read().decode("utf-8")
                )

            if data.get("responseStatus") != 200:
                raise ValueError(
                    data.get(
                        "responseDetails",
                        "Backup translation failed."
                    )
                )

            translated = data.get(
                "responseData", {}
            ).get("translatedText", "")

            translated = html.unescape(translated)

            if not translated:
                raise ValueError("No translation received.")

            self.root.after(
                0,
                self.translation_success,
                translated
            )

        except Exception as error:
            self.root.after(
                0,
                self.translation_error,
                "Google Translator is unavailable and "
                "MyMemory backup also failed: " + str(error)
            )

    # Translation Success
    def translation_success(self, translated):
        self.output_text.config(state="normal")

        self.output_text.delete("1.0", "end")

        self.output_text.insert(
            "1.0",
            translated
        )

        self.output_text.config(state="disabled")

        self.status_label.config(
            text="Translation completed successfully!"
        )

        self.translate_button.config(state="normal")

    # Translation Error
    def translation_error(self, error):
        self.status_label.config(
            text="Translation failed."
        )

        self.translate_button.config(state="normal")

        messagebox.showerror(
            "Translation Error",
            error
        )

    # Copy Translation
    def copy_translation(self):
        translated = self.output_text.get(
            "1.0", "end-1c"
        ).strip()

        if not translated:
            messagebox.showinfo(
                "Information",
                "No translation available."
            )
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(translated)

        self.status_label.config(
            text="Translation copied successfully!"
        )

    # Text To Speech
    def speak_translation(self):
        translated = self.output_text.get(
            "1.0", "end-1c"
        ).strip()

        if not translated:
            messagebox.showinfo(
                "Information",
                "Translate some text first."
            )
            return

        language_name = self.target_var.get()

        language = TTS_LANGUAGES.get(
            language_name,
            LANGUAGES[language_name]
        )

        self.status_label.config(
            text="Preparing audio..."
        )

        threading.Thread(
            target=self.generate_speech,
            args=(translated, language),
            daemon=True
        ).start()

    # Generate Speech
    def generate_speech(self, text, language):
        audio_file = None

        try:
            temp_file = tempfile.NamedTemporaryFile(
                suffix=".mp3",
                delete=False
            )

            audio_file = temp_file.name
            temp_file.close()

            tts = gTTS(
                text=text,
                lang=language
            )

            tts.save(audio_file)

            self.root.after(
                0,
                self.play_audio,
                audio_file
            )

        except Exception as error:
            if audio_file and os.path.exists(audio_file):
                os.remove(audio_file)

            self.root.after(
                0,
                self.speech_error,
                str(error)
            )

    # Speech Error
    def speech_error(self, error):
        self.status_label.config(
            text="Speech generation failed."
        )

        messagebox.showerror(
            "Speech Error",
            error
        )

    # Play Audio
    def play_audio(self, audio_file):
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()

            pygame.mixer.music.load(audio_file)
            pygame.mixer.music.play()

            self.audio_file = audio_file

            self.status_label.config(
                text="Playing audio..."
            )

            self.check_audio()

        except Exception as error:
            try:
                os.remove(audio_file)
            except OSError:
                pass

            messagebox.showerror(
                "Audio Error",
                str(error)
            )

    # Check Audio Status
    def check_audio(self):
        if pygame.mixer.music.get_busy():
            self.root.after(
                500,
                self.check_audio
            )

        else:
            pygame.mixer.music.stop()
            pygame.mixer.music.unload()

            if self.audio_file:
                try:
                    os.remove(self.audio_file)
                except OSError:
                    pass

                self.audio_file = None

            self.status_label.config(
                text="Audio finished."
            )


# Main Program
if __name__ == "__main__":

    root = tk.Tk()

    app = TranslationApp(root)

    root.mainloop()
