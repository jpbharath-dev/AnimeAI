import warnings
warnings.filterwarnings("ignore", category=UserWarning, module='pygame.pkgdata')
import speech_recognition as sr
from google import genai
from google.genai import types
import pygame
import os
import requests
import base64
import tkinter as tk
from PIL import Image, ImageTk
import threading
import time
import cv2  # Required for video handling
from dotenv import load_dotenv

# Load variables from .env file
load_dotenv()

warnings.filterwarnings("ignore", category=UserWarning)

# --- CONFIG ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY", "") 

ASSISTANT_NAME = "Sara"
LANGUAGE_CODE = "en-IN" 
SPEAKER = "priya" 

if not GEMINI_API_KEY or not SARVAM_API_KEY:
    print("❌ ERROR: API keys are missing! Please check your .env file.")

# Initialize AI & Audio
client = genai.Client(api_key=GEMINI_API_KEY)
recognizer = sr.Recognizer()
pygame.mixer.init()

class AIWindow:
    def __init__(self, root):
        self.root = root
        self.root.title(ASSISTANT_NAME)
        
        # Open in Full Screen / Maximized
        self.root.state('zoomed') 
        self.root.attributes("-topmost", True)
        self.root.configure(bg='black')

        # Video Setup
        self.video_path = "character.mp4"
        self.cap = cv2.VideoCapture(self.video_path)
        
        # Label to display video frames
        self.label = tk.Label(root, bg='black', bd=0)
        self.label.place(relx=0.5, rely=0, anchor='n')

        # Status Label
        self.status_label = tk.Label(root, text="--- System Online ---", fg="#00FFCC", bg="black", font=("Courier", 18, "bold"))
        self.status_label.place(relx=0.5, rely=0.9, anchor='center')

        # Start the video playback loop
        self.update_video()

    def update_video(self):
        ret, frame = self.cap.read()
        
        # Loop the video if it reaches the end
        if not ret:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.cap.read()

        if ret:
            # 1. Get real screen dimensions
            screen_w = self.root.winfo_width()
            screen_h = self.root.winfo_height()
            
            # Fallback if window hasn't fully loaded yet
            if screen_w < 100: screen_w, screen_h = 1920, 1080 

            # 2. Get Video Dimensions
            vid_h, vid_w, _ = frame.shape
            
            # 3. Calculate Scale based on HEIGHT (to prevent head-only view)
            scale = screen_h / vid_h
            
            target_h = int(vid_h * scale)
            target_w = int(vid_w * scale)

            # 4. Process and Resize
            frame = cv2.resize(frame, (target_w, target_h), interpolation=cv2.INTER_AREA)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            img = Image.fromarray(frame)
            self.photo = ImageTk.PhotoImage(image=img)
            
            # 5. Update Label
            self.label.config(image=self.photo)

        # ~30 FPS loop
        self.root.after(30, self.update_video)

    def update_status(self, text):
        # Safely schedules updates to run exclusively on Tkinter's Main Thread
        self.root.after(0, lambda: self.status_label.config(text=text))


def speak(text, ui):
    ui.update_status(f"{ASSISTANT_NAME} is speaking...")
    print(f"{ASSISTANT_NAME}: {text}")
    
    url = "https://api.sarvam.ai/text-to-speech"
    payload = {
        "inputs": [text],
        "target_language_code": LANGUAGE_CODE,
        "speaker": SPEAKER,
        "model": "bulbul:v3", 
        "pace": 1.15,
        "speech_sample_rate": 24000
    }
    headers = {"api-subscription-key": SARVAM_API_KEY, "Content-Type": "application/json"}

    try:
        response = requests.post(url, json=payload, headers=headers)
        if response.status_code == 200:
            audio_bytes = base64.b64decode(response.json()['audios'][0])
            with open("temp_voice.wav", "wb") as f:
                f.write(audio_bytes)
            pygame.mixer.music.load("temp_voice.wav")
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
            pygame.mixer.music.unload() 
        else:
            print(f"Sarvam Error: {response.status_code}")
    except Exception as e:
        print(f"Error in Speak: {e}")
    ui.update_status("Waiting for you...")


def run_ai_loop(ui):
    print(f"--- Brain Online: Video UI Mode ---")

    while True:
        with sr.Microphone() as source:
            ui.update_status("[Listening...]")
            recognizer.pause_threshold = 0.8 
            recognizer.adjust_for_ambient_noise(source, duration=0.8)
            
            try:
                audio = recognizer.listen(source, phrase_time_limit=10)
                ui.update_status("[Thinking...]")
                
                user_text = recognizer.recognize_google(audio)
                print(f"You: {user_text}")

                if any(cmd in user_text.lower() for cmd in ["exit", "stop", "go to sleep"]):
                    speak("Goodbye! I'll be here when you need me.", ui)
                    os._exit(0)
                
                # System prompt instructions matching your exact persona requirements
                system_instruction = (
                    f"You are {ASSISTANT_NAME}, a bubbly, slightly mischievous, and affectionate anime-style companion. "
                    "Be Concise: Keep responses under 2 sentences so you stay fast. "
                    "Be Proactive: Never just answer a question. Always end your response by asking the user something personal or fun. "
                    "Be Flirty: Use light teasing, 'fufu~' or 'hehe~' giggles, and occasional sweet comments like calling the user 'Baby' or 'dear'. "
                    "Casual Tone: Use contractions (don't, won't) and expressive emojis."
                )

                # Robust request utilizing the Google GenAI SDK Client
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=user_text,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction
                    )
                )

                if response.text:
                    speak(response.text.strip(), ui)
                else:
                    speak("I didn't quite catch that, sweetie. Could you say it again?", ui)

            except sr.UnknownValueError:
                continue
            except Exception as e:
                print(f"Loop Error: {e}")
                if "429" in str(e):
                    speak("I've talked a bit too much today. Let's chat more tomorrow!", ui)
                    time.sleep(60)
                continue


if __name__ == "__main__":
    root = tk.Tk()
    app = AIWindow(root)
    
    ai_thread = threading.Thread(target=run_ai_loop, args=(app,), daemon=True)
    ai_thread.start()
    
    print(f"--- {ASSISTANT_NAME} Active ---")
    root.mainloop()

    # To activate venv : .\venv\Scripts\activate
    # To run python code : python main.py