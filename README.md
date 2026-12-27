# ResumeAI Coach

An AI-powered resume analysis and interview preparation application built with Python and Streamlit.

## Features

- **Resume Analyzer:** Upload a PDF resume and receive AI-powered feedback.
- **Resume Review:** Review resume analysis and recommendations.
- **Interview Practice:** Generate technical, project-based, and HR interview questions.
- **Answer Practice:** Submit interview answers and receive AI-powered feedback and scores.
- **Practice History:** View previous interview attempts and export practice records as CSV.
- **Saved Resumes:** Save and manage previously uploaded resumes.
- **Dashboard:** Track interview practice performance and progress.

## Technologies Used

- Python
- Streamlit
- Google Gemini API
- SQLite
- PyPDF
- Pydantic

## Project Structure

```text
Resume_interviw_AI_coach/
│
├── app.py
├── ai_service.py
├── database.py
├── question_generator.py
├── resume_parser.py
├── requirements.txt
├── .gitignore
├── .env
├── resume_coach.db
│
└── .streamlit/
    └── config.toml
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Resume_interviw_AI_coach
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure the API key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder with your own Gemini API key. Never upload your API key to GitHub.

### 6. Run the application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## Security

- Keep API keys inside `.env`.
- Do not upload `.env` or your virtual environment to GitHub.
- Keep personal resumes and database records private.

## Author

Developed as a Python project to explore AI-powered resume analysis and interview preparation.