import os
import re
import time
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables from the local .env file (if it exists)
load_dotenv()

# Use a fast, supported free-tier Gemini Flash model with stable API version v1
MODEL_NAME = "gemini-3.5-flash-lite"
API_VERSION = "v1"

# Reasonable output token limits per feature to keep responses fast and concise
MAX_OUTPUT_TOKENS = {
    "ask": 350,
    "summarize": 250,
    "quiz": 500,
}


@st.cache_resource
def get_gemini_client(api_key: str) -> genai.Client:
    """Reuse a single Gemini API client across requests to reduce connection overhead."""
    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(api_version=API_VERSION),
    )


def get_api_key() -> str:
    """Safely read the Gemini API key from environment variables or Streamlit secrets."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    # Optional fallback for Streamlit Community Cloud secrets
    if not api_key:
        try:
            api_key = str(st.secrets.get("GEMINI_API_KEY", "")).strip()
        except Exception:
            api_key = ""

    # Ignore the placeholder value from .env.example
    if api_key == "your_gemini_api_key_here":
        return ""

    return api_key


def is_quota_error(error_message: str) -> bool:
    """Check if an API error happened because the free-tier quota was reached."""
    text = error_message.lower()
    quota_keywords = ["429", "resource_exhausted", "quota", "rate limit", "too many requests"]
    return any(keyword in text for keyword in quota_keywords)


def get_demo_response(task_type: str, user_input: str) -> str:
    """Return a clean sample response when Demo Mode is active or quota is exhausted."""
    cleaned_input = user_input.strip()

    if task_type == "ask":
        return (
            f"### Sample Answer (Demo Mode)\n\n"
            f"**Your Question:** {cleaned_input}\n\n"
            f"**Simple Explanation:**\n"
            f"- Start by breaking **{cleaned_input}** into its core idea and key terms.\n"
            f"- Focus on *what it is*, *why it matters*, and *one real-world example*.\n"
            f"- To review for exams, try explaining the concept in 2–3 sentences in your own words.\n\n"
            f"*Tip: Connect a free Google Gemini API key in your `.env` file to get live AI answers.*"
        )

    if task_type == "summarize":
        # Split pasted notes into sentences so the demo summary reflects the user's text
        sentences = [
            s.strip()
            for s in re.split(r"(?<=[.!?])\s+|\n+", cleaned_input)
            if s.strip()
        ]
        key_points = sentences[:4] if sentences else [cleaned_input]
        bullets = "\n".join(f"- {point}" for point in key_points)
        return (
            f"### Notes Summary (Demo Mode)\n\n"
            f"**Key Takeaways:**\n"
            f"{bullets}\n\n"
            f"*Tip: This is a basic offline preview. Turn off Demo Mode with a valid Gemini API key for an AI-generated summary.*"
        )

    if task_type == "quiz":
        topic = cleaned_input
        return (
            f"### 5-Question Quiz on {topic} (Demo Mode)\n\n"
            f"**Q1.** What is the main definition or purpose of **{topic}**?\n"
            f"**Answer:** {topic} is a key concept studied in this subject that explains how its core principles work together.\n\n"
            f"**Q2.** What are two important components or characteristics of **{topic}**?\n"
            f"**Answer:** Its fundamental structure/rules and the way it is applied to solve real-world problems.\n\n"
            f"**Q3.** Why is **{topic}** important for students to learn?\n"
            f"**Answer:** It builds foundational knowledge needed for advanced topics and practical problem-solving.\n\n"
            f"**Q4.** Give one common example or use case of **{topic}**.\n"
            f"**Answer:** A textbook or classroom example demonstrating how {topic} behaves in practice.\n\n"
            f"**Q5.** What is a common mistake people make when studying **{topic}**?\n"
            f"**Answer:** Memorizing terms without understanding the underlying cause-and-effect relationship.\n\n"
            f"*Tip: Add a free Gemini API key in `.env` to generate custom AI quiz questions.*"
        )

    return "Demo Mode response is not available for this task."


def generate_ai_response(prompt: str, task_type: str, user_input: str, demo_mode: bool) -> tuple[str, str]:
    """
    Call the Google Gemini API (free tier) or return a Demo Mode sample response.

    Returns:
        tuple[str, str]: (response_text, status_message)
    """
    if demo_mode:
        return get_demo_response(task_type, user_input), "info:Demo Mode is ON — showing sample response."

    api_key = get_api_key()
    if not api_key:
        return (
            get_demo_response(task_type, user_input),
            "warning:No `GEMINI_API_KEY` found in `.env`. Showing a Demo Mode sample response instead.",
        )

    client = get_gemini_client(api_key)
    config = types.GenerateContentConfig(
        max_output_tokens=MAX_OUTPUT_TOKENS.get(task_type, 350),
        temperature=0.4,
        thinking_config=types.ThinkingConfig(
            thinking_level=types.ThinkingLevel.MINIMAL
        ),
    )

    for attempt in range(2):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
                config=config,
            )
            if response and response.text:
                return response.text, ""
            return (
                get_demo_response(task_type, user_input),
                "warning:The AI returned an empty response. Showing a Demo Mode sample response instead.",
            )
        except Exception as exc:
            error_text = str(exc)
            if is_quota_error(error_text):
                return (
                    get_demo_response(task_type, user_input),
                    "warning:Gemini API free-tier quota is exhausted or rate-limited. Switched to Demo Mode automatically.",
                )
            # Retry once on temporary free-tier high-demand (503) spikes
            if attempt == 0 and ("503" in error_text or "UNAVAILABLE" in error_text):
                time.sleep(0.5)
                continue
            return (
                "",
                f"error:Could not connect to Gemini API: {error_text}. Check your API key or enable Demo Mode in the sidebar.",
            )


def show_status_message(status: str) -> None:
    """Display a Streamlit banner based on the status prefix."""
    if not status:
        return
    level, message = status.split(":", 1)
    if level == "info":
        st.info(message)
    elif level == "warning":
        st.warning(message)
    elif level == "error":
        st.error(message)


def main() -> None:
    st.set_page_config(
        page_title="AI Study Assistant Agent",
        page_icon="🎓",
        layout="centered",
    )

    st.title("🎓 AI Study Assistant Agent")
    st.write("A simple study helper built with Python, Streamlit, and Google Gemini (Free Tier).")

    # --- Sidebar ---
    st.sidebar.header("Settings")
    api_key_available = bool(get_api_key())

    if api_key_available:
        st.sidebar.success("Gemini API Connected Successfully")
    else:
        st.sidebar.warning("Gemini API Key: Not found")

    demo_mode = st.sidebar.checkbox(
        "Enable Demo Mode (Sample Responses)",
        value=not api_key_available,
        help="Use built-in sample responses without calling the Gemini API.",
    )

    if not api_key_available:
        st.sidebar.markdown("---")
        st.sidebar.subheader("How to Add Your Free API Key")
        st.sidebar.markdown(
            "1. Get a free key from [Google AI Studio](https://aistudio.google.com/apikey).\n"
            "2. Create a file named `.env` in this folder.\n"
            "3. Add this line:\n"
            "   `GEMINI_API_KEY=your_key_here`\n"
            "4. Restart Streamlit."
        )

    # --- Main Feature Tabs ---
    tab_ask, tab_summarize, tab_quiz = st.tabs(
        ["💬 Ask AI", "📝 Notes Summarizer", "❓ Quiz Generator"]
    )

    # Feature 1: Ask AI
    with tab_ask:
        st.subheader("Ask a Study Question")
        question = st.text_area(
            "Enter your question:",
            placeholder="Example: Explain photosynthesis in simple words.",
            height=120,
        )

        if st.button("Get Answer", type="primary", key="ask_btn"):
            if not question.strip():
                st.warning("Please type a question first.")
            else:
                prompt = (
                    "You are a helpful college study tutor. "
                    "Answer the student's question concisely in simple language "
                    "(keep it brief: 1 short paragraph or 3-5 bullet points).\n\n"
                    f"Question: {question.strip()}"
                )
                with st.spinner("Generating answer..."):
                    answer, status = generate_ai_response(prompt, "ask", question, demo_mode)
                show_status_message(status)
                if answer:
                    st.markdown(answer)

    # Feature 2: Notes Summarizer
    with tab_summarize:
        st.subheader("Summarize Your Study Notes")
        notes = st.text_area(
            "Paste your notes here:",
            placeholder="Paste a paragraph or lecture notes you want summarized...",
            height=180,
        )

        if st.button("Summarize Notes", type="primary", key="summarize_btn"):
            if not notes.strip():
                st.warning("Please paste some notes to summarize.")
            else:
                prompt = (
                    "You are a helpful study assistant. "
                    "Summarize the following student notes into a short, clear list of "
                    "4 to 6 bullet points highlighting only the key ideas.\n\n"
                    f"Notes:\n{notes.strip()}"
                )
                with st.spinner("Summarizing notes..."):
                    summary, status = generate_ai_response(prompt, "summarize", notes, demo_mode)
                show_status_message(status)
                if summary:
                    st.markdown(summary)

    # Feature 3: Quiz Generator
    with tab_quiz:
        st.subheader("Generate a 5-Question Quiz")
        topic = st.text_input(
            "Enter a topic:",
            placeholder="Example: Python Loops, World War II, Newton's Laws",
        )

        if st.button("Generate Quiz", type="primary", key="quiz_btn"):
            if not topic.strip():
                st.warning("Please enter a topic first.")
            else:
                prompt = (
                    "You are a helpful college teacher. "
                    f"Create exactly 5 short, beginner-friendly study questions with brief 1-sentence answers "
                    f"about: '{topic.strip()}'.\n\n"
                    "Format each item cleanly like this:\n"
                    "**Q1.** Question text\n"
                    "**Answer:** Brief answer\n"
                )
                with st.spinner("Creating your 5-question quiz..."):
                    quiz, status = generate_ai_response(prompt, "quiz", topic, demo_mode)
                show_status_message(status)
                if quiz:
                    st.markdown(quiz)


if __name__ == "__main__":
    main()
