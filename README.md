# 🎬 vid.ai — Meeting Intelligence & Video Assistant

`vid.ai` is a premium, AI-powered meeting intelligence assistant designed to save hours of manual review. It ingests video/audio files or YouTube links, transcribes the speech locally or via specialized APIs, generates high-quality structured summaries and action items, and hosts an interactive RAG (Retrieval-Augmented Generation) chat assistant to let you query the meeting content directly.

---

## 📸 Dashboard Preview

Here is a preview of the premium dark-themed dashboard UI of **vid.ai**:

![vid.ai Meeting Intelligence Dashboard](/assets/image.png)

---

## 💡 What We Are Building & How It Helps

### The Problem

Professionals, students, and creators spend hours sitting through recorded meetings, lectures, and webinars to capture key takeaways, follow-ups, and answers to specific questions. Scrubbing through audio or skimming raw transcripts is tedious and inefficient.

### The Solution

`vid.ai` acts as an automated, offline-first (and API-supported) intelligence layer over your media files. Within minutes of uploading a video or providing a YouTube link, the application:

1. **Processes & Chunks Audio**: Downsamples and formats audio into structured wav chunks.
2. **Transcribes Speech**: Uses local Whisper model or remote translation APIs.
3. **Summarizes the Meeting**: Condenses hours of audio into professional, structured bullet points.
4. **Extracts Key Insights**: Automatically pulls out Action Items (with owners and deadlines), Key Decisions, and Open Questions.
5. **Interactive RAG Chatbot**: Builds a semantic index of the meeting transcript, allowing you to ask specific questions (e.g., *"What did Akshat say about the Q3 budget?"*) and get pinpointed responses with context.

---

## 🌟 Key Features

- **Dual-Engine Speech-to-Text**:
  - **English**: Local, privacy-friendly transcription using OpenAI's **Whisper** (runs locally on CPU or GPU).
  - **Hinglish**: Translation-focused transcription powered by **Sarvam AI**, which automatically translates mixed Hindi-English speech into clean English text.
- **Robust Audio Pipeline**: Downloads YouTube videos, converts any media format to standard 16kHz mono WAV files, and splits audio into 10-minute segments to avoid system memory issues.
- **Intelligent Summarization & Extraction**: Orchestrated using **LangChain** and **Mistral AI** (`mistral-small-latest`) to output precise Titles, Summaries, Action Items, Key Decisions, and Open Questions.
- **ChromaDB Vector Store (RAG)**: Automatically slices transcripts into semantic chunks, generates embeddings using `all-MiniLM-L6-v2`, indexes them in ChromaDB, and builds an LLM-backed query pipeline.
- **Premium User Interfaces**:
  - **Streamlit Web Dashboard**: Built with a sleek custom dark mode, custom typography (Space Grotesk & Fira Code), interactive pipeline progress bars, and custom cards that reveal sequentially.
  - **Terminal-Based CLI**: A lightweight CLI interface for headless server setups or rapid developer testing.

---

## 🧬 System Architecture

```mermaid
graph TD
    A[User Input: YouTube URL / Local File] --> B[Audio Processor]
    B -->|Convert/Resample| C[16kHz Mono WAV File]
    C -->|Split into 10-min Chunks| D[Audio Chunks]
    D --> E{Language Choice}
    
    E -->|English| F[Local Whisper STT]
    E -->|Hinglish| G[Sarvam AI STT + Translate]
    
    F --> H[Full Meeting Transcript]
    G --> H
    
    H --> I[Mistral AI Summarizer]
    H --> J[Mistral AI Extractor]
    H --> K[Chroma DB Vector Index]
    
    I --> L[Title & Bullet Summary]
    J --> M[Action Items, Decisions, Questions]
    K --> N[RAG Chat Engine]
    
    L --> O[Streamlit UI / CLI Terminal]
    M --> O
    N --> O
```

---

## 📁 Project Directory Structure

The codebase is organized into modular components separated by responsibility:

```
AI-Video-Assistant-/
├── .streamlit/
│   └── config.toml           # Streamlit configuration parameters
├── assets/
│   └── dashboard_mockup.png  # UI mockup for the README
├── core/
│   ├── transcriber.py        # Speech-to-Text routing (Whisper / Sarvam AI)
│   ├── summarizer.py         # Title & meeting summary generators (Mistral AI)
│   ├── extractor.py          # Action items, key decisions, & open questions extraction
│   ├── vector_store.py       # Chroma vector store setup & embeddings indexing
│   └── rag_engine.py         # Retrieval-Augmented Generation query chain
├── downloades/               # Temporary folder for downloaded YouTube audios
├── utils/
│   └── audio_processor.py    # FFmpeg setup, conversions, downloading, and chunking
├── vector_db/                # Persisted ChromaDB SQLite data store
├── .env.example              # Sample environment variable template
├── app.py                    # Main Streamlit web application (UI & State)
├── main.py                   # Main CLI entry point
├── Requirements.txt          # Python project dependencies
└── README.md                 # Project documentation
```

### Module Breakdown

- **[app.py](file:///c:/Users/shubh/OneDrive/Desktop/other%20works/AI-Video-Assistant-/app.py)**: Orchestrates the Streamlit UI, renders custom CSS and animations, handles session states, and coordinates the sequential execution of the pipeline.

- **[main.py](file:///c:/Users/shubh/OneDrive/Desktop/other%20works/AI-Video-Assistant-/main.py)**: Serves as the entry point for the terminal CLI interface.
- **[core/transcriber.py](file:///c:/Users/shubh/OneDrive/Desktop/other%20works/AI-Video-Assistant-/core/transcriber.py)**: Loads the Whisper model locally or communicates with Sarvam AI's REST endpoint. Handles splitting chunks into <= 25s sub-pieces to accommodate Sarvam's API limitations.
- **[core/summarizer.py](file:///c:/Users/shubh/OneDrive/Desktop/other%20works/AI-Video-Assistant-/core/summarizer.py)**: Implements Map-Reduce summarization chains for long transcripts using Mistral AI.
- **[core/extractor.py](file:///c:/Users/shubh/OneDrive/Desktop/other%20works/AI-Video-Assistant-/core/extractor.py)**: Extracts structured text lists for key takeaways, owners, and deadlines.
- **[core/vector_store.py](file:///c:/Users/shubh/OneDrive/Desktop/other%20works/AI-Video-Assistant-/core/vector_store.py)**: Configures the recursive text splitter, sets up CPU-based sentence-transformer embeddings, and manages database deletions between runs.
- **[core/rag_engine.py](file:///c:/Users/shubh/OneDrive/Desktop/other%20works/AI-Video-Assistant-/core/rag_engine.py)**: Houses the LangChain LCEL expression logic, template prompt engineering, and retriever query handlers.
- **[utils/audio_processor.py](file:///c:/Users/shubh/OneDrive/Desktop/other%20works/AI-Video-Assistant-/utils/audio_processor.py)**: Auto-detects FFmpeg in system path (including Winget installs), downloads streams using `yt-dlp`, resamples files, and exports audio.

---

## 🛠️ Technology Stack

- **Audio Management**: `yt-dlp` (downloads streams), `pydub` (audio slicing and formatting), `ffmpeg` (media encoding/decoding)
- **Speech Recognition (STT)**: `openai-whisper` (local inference), `requests` & `Sarvam AI API` (Hinglish/translation)
- **Framework & LLM**: `langchain` (LCEL piping), `langchain-mistralai` (Mistral small inference)
- **Vector DB & Search**: `chromadb` (vector indexing), `sentence-transformers` (all-MiniLM-L6-v2 embeddings)
- **Frontend Dashboard**: `streamlit` (UI grid, Markdown styling, dynamic charts, state management)

---

## 🚀 Getting Started

### Prerequisites

1. **Python 3.10+**: Ensure Python is installed on your system.
2. **FFmpeg**: Required for audio decoding, processing, and chunking.
   - **Windows (Recommended)**: Run `winget install Gyan.FFmpeg` in PowerShell, or download it manually and add its `bin` folder to your System PATH.
   - **macOS**: Run `brew install ffmpeg`.
   - **Linux**: Run `sudo apt install ffmpeg`.

### Installation

1. **Clone the repository and enter the directory**:

   ```bash
   cd AI-Video-Assistant-
   ```

2. **Create and activate a virtual environment**:

   ```bash
   python -m venv .venv
   
   # On Windows:
   .venv\Scripts\activate
   
   # On macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install the dependencies**:

   ```bash
   pip install -r Requirements.txt
   ```

4. **Set Up Environment Variables**:
   Create a `.env` file in the root of the project:

   ```env
   MISTRAL_API_KEY=your_mistral_api_key_here
   SARVAM_API_KEY=your_sarvam_api_key_here  # Required only if using Hinglish transcription
   WHISPER_MODEL=small                      # Optional. Options: tiny, base, small, medium, large
   ```

---

## 💻 How to Run

### 1. Web Dashboard (Streamlit)

To launch the beautiful, interactive frontend dashboard with step-by-step progress tracking:

```bash
streamlit run app.py
```

Open the provided local link (usually `http://localhost:8501`) in your web browser.

### 2. Terminal CLI

To run the video analysis pipeline quickly directly inside your terminal:

```bash
python main.py
```

Follow the terminal prompts to input your YouTube URL or file path, choose the language, and interactively query your meeting transcript directly inside the shell.

---

## 💡 Best Practices for Use

- **Hardware Acceleration**: If you have an NVIDIA GPU, make sure PyTorch is installed with CUDA support to dramatically speed up local Whisper transcription.
- **Large Videos**: For videos longer than 2 hours, using the `small` or `base` Whisper model is recommended to avoid heavy memory/CPU load on standard laptops.
- **Chroma Re-indexing**: The application automatically clears previous Chroma vectors before importing a new video to ensure you are only chatting with the context of the active session.
