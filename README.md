# 🌸 Sara: Interactive Voice-Enabled Anime Assistant

An interactive desktop AI assistant that brings an animated character to life using real-time voice processing and advanced AI orchestration. The application pairs a responsive UI loop with low-latency LLM responses and realistic text-to-speech synchronization.

---

## 🚀 Key Architectural Features
* **Asynchronous Multi-Threading:** Built with a clean threading layout that decouples heavy speech-to-text decoding and API network overhead from the primary Tkinter runtime thread, maintaining a solid 30 FPS interface.
* **Intelligent Audio Capture:** Uses ambient noise calibration to gracefully handle real-time microphone stream input under varying background sound conditions.
* **Personality Orchestration:** Integrates structural system configurations natively via the Google GenAI SDK to form a persistent, conversational personality persona.

---

## 🛠️ Local System Configuration

1. **Clone the Repository:**
   ```bash
   git clone [https://github.com/jpbharath-dev/AnimeAI.git](https://github.com/jpbharath-dev/AnimeAI.git)
   cd AnimeAI