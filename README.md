# 🎓 AI Study Assistant Agent

A simple, beginner-friendly college project built with **Python**, **Streamlit**, and the **Google Gemini API (Free Tier)**.

## Features

1. **Ask AI** – Ask any study question and get a clear, student-friendly explanation.
2. **Notes Summarizer** – Paste your lecture or textbook notes to get a short bullet-point summary.
3. **Quiz Generator** – Enter any topic to generate 5 study questions with answers.
4. **Demo Mode** – Works even without an API key and automatically shows sample responses if the free-tier API quota is exhausted.

## Tech Stack (100% Free)

- **Python 3.10+**
- **Streamlit** (Web UI)
- **Google Gemini API – Free Tier** (`google-genai` SDK using `gemini-3.5-flash-lite` on API `v1`)
- **python-dotenv** (Loads your API key securely from a local `.env` file)

## Project Structure

```text
Ai student agent/
├── app.py              # Main Streamlit application
├── requirements.txt    # Free Python dependencies
├── .env.example        # Template showing how to store your API key
├── .gitignore          # Prevents uploading .env or virtual env to Git
└── README.md           # Project setup and usage guide
```

## How to Run Locally in VS Code

### 1. Open the Project Folder
Open this folder in **VS Code** (`File` -> `Open Folder...`) and open the integrated terminal (`Ctrl + ~`).

### 2. Create and Activate a Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

> If PowerShell blocks script execution, run this once and try activating again:
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
> ```

**Windows (Command Prompt):**
```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Required Libraries
```bash
pip install -r requirements.txt
```

### 4. Add Your Free Google Gemini API Key (Securely)
1. Go to [Google AI Studio](https://aistudio.google.com/apikey) and sign in with your Google account.
2. Click **Create API key** (free tier — no credit card required).
3. Copy `.env.example` to a new file named `.env` in this folder.
4. Put your real key inside `.env`:
   ```env
   GEMINI_API_KEY=your_actual_api_key_here
   ```
5. **Never hardcode your API key in `app.py`** and never upload `.env` to GitHub (`.gitignore` already excludes it).

> **Note:** If you want to test the app immediately without an API key, you can skip Step 4 — the app will automatically enable **Demo Mode** with sample responses!

### 5. Run the App
```bash
streamlit run app.py
```

Streamlit will start locally and open the app in your browser (usually at `http://localhost:8501`).

## Optional: Free Deployment (Streamlit Community Cloud)

Deployment is completely optional for a college assignment, but if you want to share a live link:
1. Push this project to a GitHub repository (make sure `.env` is **not** uploaded).
2. Go to [share.streamlit.io](https://share.streamlit.io/) and sign in with GitHub.
3. Click **New app**, select your repository and `app.py`.
4. Open **Advanced settings -> Secrets** and add:
   ```toml
   GEMINI_API_KEY = "your_actual_api_key_here"
   ```
5. Click **Deploy**.
