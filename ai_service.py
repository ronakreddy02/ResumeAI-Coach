import os
import streamlit as st

from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        api_key = None

if not api_key:
    raise ValueError("Gemini API key not found!")

# Create Gemini client
client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash-lite"


def ask_gemini(prompt):
    """Send a prompt to Gemini and return its response."""

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    return response.text


def analyze_resume(resume_text):
    """Analyze resume and organize its information."""

    prompt = f"""
    Analyze the following resume.

    Extract information into these categories:

    1. Skills
    2. Projects
    3. Work Experience
    4. Education

    Use clear headings and bullet points.
    Do not invent information.

    Resume:
    {resume_text}
    """

    return ask_gemini(prompt)