
import re
import csv
import io
import streamlit as st

from resume_parser import extract_text_from_pdf
from ai_service import analyze_resume
from question_generator import (
    generate_technical_questions,
    generate_project_questions,
    generate_hr_questions,
    generate_sample_answer,
    evaluate_interview_answer,
)
from database import (
    create_database,
    save_resume,
    get_all_resumes,
    delete_resume,
    save_practice_history,
    get_practice_history,
    get_practice_statistics,
    delete_practice_history,
)


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="ResumeAI Coach",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>

/* Name and other text input fields */
div[data-testid="stTextInput"] input {
    background-color: #ffffff !important;
    color: #172554 !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 10px !important;
}

/* Input placeholder */
div[data-testid="stTextInput"] input::placeholder {
    color: #64748b !important;
    opacity: 1 !important;
}

/* Text area */
div[data-testid="stTextArea"] textarea {
    background-color: #ffffff !important;
    color: #172554 !important;
}

/* PDF uploader */
div[data-testid="stFileUploader"] section {
    background-color: #ffffff !important;
    border: 1px dashed #94a3b8 !important;
    border-radius: 12px !important;
}

/* PDF uploader text */
div[data-testid="stFileUploader"] section,
div[data-testid="stFileUploader"] section span,
div[data-testid="stFileUploader"] section small {
    color: #334155 !important;
}

/* Upload button */
div[data-testid="stFileUploader"] button {
    background-color: #e2e8f0 !important;
    color: #172554 !important;
    border: 1px solid #cbd5e1 !important;
}

/* Labels */
div[data-testid="stTextInput"] label,
div[data-testid="stFileUploader"] label {
    color: #334155 !important;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# DATABASE INITIALIZATION
# =========================================================

@st.cache_resource
def initialize_database():
    create_database()


initialize_database()


# =========================================================
# SESSION STATE
# =========================================================

DEFAULTS = {
    "resume_text": "",
    "candidate_name": "",
    "analysis": "",
    "technical_questions": "",
    "project_questions": "",
    "hr_questions": "",
    "sample_answer": "",
    "answered_question": "",
    "answer_feedback": "",
    "navigation": "Dashboard",
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(
    """
    <style>

    :root {
        --navy: #14213d;
        --blue: #2563eb;
        --blue-hover: #1d4ed8;
        --page: #f5f7fb;
        --text: #172554;
        --muted: #64748b;
        --border: #e2e8f0;
        --white: #ffffff;
    }

    /* Hide Streamlit top header and toolbar */

    [data-testid="stHeader"],
    [data-testid="stToolbar"],
    [data-testid="stDecoration"] {
        display: none !important;
    }

    #MainMenu,
    footer {
        visibility: hidden !important;
    }

    /* Main application background */

    .stApp {
        background: var(--page) !important;
        color: var(--text) !important;
    }

    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"] {
        background: var(--page) !important;
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 1240px;
        padding-top: 2rem;
        padding-bottom: 2.5rem;
    }

    /* Sidebar */

    [data-testid="stSidebar"] {
        background: var(--navy) !important;
        border-right: 1px solid #263653;
    }

    [data-testid="stSidebar"] * {
        color: #f8fafc;
    }

    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        color: #cbd5e1 !important;
    }

    /* Sidebar navigation buttons */

    [data-testid="stSidebar"] .stButton > button {
        background: transparent !important;
        color: #f8fafc !important;
        border: 1px solid transparent !important;
        border-radius: 9px !important;
        text-align: left !important;
        justify-content: flex-start !important;
        min-height: 48px;
        font-size: 0.96rem;
        font-weight: 500;
    }

    [data-testid="stSidebar"] .stButton > button p {
        color: #f8fafc !important;
    }

    [data-testid="stSidebar"] .stButton > button:hover {
        background: #263b60 !important;
        border-color: #3b5279 !important;
    }

    [data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background: var(--blue) !important;
        border-color: var(--blue) !important;
    }

    /* Typography */

    h1, h2, h3, h4 {
        color: var(--text) !important;
        letter-spacing: -0.02em;
    }

    p, li, label {
        color: #475569;
    }

    /* Dashboard hero */

    .hero {
        background: linear-gradient(
            115deg,
            #14213d 0%,
            #1d4ed8 100%
        ) !important;
        border-radius: 16px;
        padding: 25px 28px;
        margin-bottom: 22px;
        box-shadow: 0 8px 22px rgba(20, 33, 61, 0.10);
    }

    .hero h2 {
        color: #ffffff !important;
        font-size: clamp(1.35rem, 2.5vw, 1.9rem);
        line-height: 1.25;
        margin: 0 0 8px 0;
    }

    .hero p {
        color: #eaf0ff !important;
        font-size: 0.98rem;
        margin: 0;
        line-height: 1.55;
    }

    .eyebrow {
        color: #bfdbfe !important;
        text-transform: uppercase;
        letter-spacing: 0.10em;
        font-size: 0.72rem;
        font-weight: 700;
        margin-bottom: 8px;
    }

    .section-subtitle {
        color: var(--muted) !important;
        font-size: 0.92rem;
        margin-top: -9px;
        margin-bottom: 18px;
    }

    /* Cards */

    .app-card {
        background: #ffffff !important;
        border: 1px solid var(--border);
        border-radius: 13px;
        padding: 17px 18px;
        min-height: 132px;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.035);
        margin-bottom: 9px;
    }

    .app-card .card-icon {
        font-size: 1.25rem;
        margin-bottom: 7px;
    }

    .app-card h3 {
        color: var(--text) !important;
        font-size: 1.02rem;
        font-weight: 700;
        margin: 0 0 7px 0;
    }

    .app-card p {
        color: var(--muted) !important;
        font-size: 0.86rem;
        line-height: 1.5;
        margin: 0;
    }

    /* Buttons */

    .stButton > button {
        background: var(--blue) !important;
        color: #ffffff !important;
        border: 1px solid var(--blue) !important;
        border-radius: 9px !important;
        min-height: 40px;
        padding: 0.48rem 0.85rem !important;
        font-weight: 650 !important;
    }

    .stButton > button p,
    .stButton > button span {
        color: #ffffff !important;
    }

    .stButton > button:hover {
        background: var(--blue-hover) !important;
        border-color: var(--blue-hover) !important;
    }

    /* Practice History: keep the CSV download strip light and readable. */
    [data-testid="stDownloadButton"] > button,
    .stDownloadButton > button {
        background: #eff6ff !important;
        background-color: #eff6ff !important;
        color: #1e3a8a !important;
        border: 1px solid #bfdbfe !important;
        border-radius: 9px !important;
    }

    [data-testid="stDownloadButton"] > button p,
    [data-testid="stDownloadButton"] > button span,
    .stDownloadButton > button p,
    .stDownloadButton > button span {
        color: #1e3a8a !important;
    }

    [data-baseweb="popover"] [role="listbox"],
    [data-baseweb="menu"],
    [data-baseweb="menu"] li {
        background: #ffffff !important;
        color: #172554 !important;
    }

    [data-baseweb="menu"] li:hover,
    [data-baseweb="menu"] li[aria-selected="true"] {
        background: #eff6ff !important;
        color: #1e3a8a !important;
    }

    /* Inputs */

    .stTextInput input,
    .stTextArea textarea,
    .stSelectbox [data-baseweb="select"] > div {
        background: #ffffff !important;
        color: var(--text) !important;
        border-radius: 9px !important;
        border-color: #cbd5e1 !important;
    }

    [data-testid="stFileUploader"] {
        background: #ffffff !important;
        border: 1px dashed #94a3b8 !important;
        border-radius: 12px;
        padding: 10px;
    }

    /* Metrics */

    [data-testid="stMetric"] {
        background: #ffffff !important;
        border: 1px solid var(--border) !important;
        border-radius: 12px;
        padding: 13px 15px;
    }

    [data-testid="stMetricLabel"],
    [data-testid="stMetricValue"] {
        color: var(--text) !important;
    }

    /* IMPORTANT: Light backgrounds for all expanders */

    [data-testid="stExpander"],
    [data-testid="stExpander"] details,
    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] [data-testid="stExpanderDetails"] {
        background: #ffffff !important;
        background-color: #ffffff !important;
        color: var(--text) !important;
        border-color: var(--border) !important;
    }

    [data-testid="stExpander"] summary:hover {
        background: #eff6ff !important;
    }

    [data-testid="stExpander"] summary p,
    [data-testid="stExpander"] summary span,
    [data-testid="stExpander"] p,
    [data-testid="stExpander"] li {
        color: #172554 !important;
    }

    /* IMPORTANT: Remove dark backgrounds inside alerts */

    [data-testid="stAlert"],
    [data-testid="stAlert"] > div,
    [data-testid="stAlert"] [data-testid="stMarkdownContainer"],
    [data-testid="stNotificationContent"],
    .stAlert {
        background: #ffffff !important;
        background-color: #ffffff !important;
        color: #172554 !important;
    }

    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span {
        color: #172554 !important;
    }

    /* Generated questions and empty-state sections */

    .question-placeholder {
        background: #ffffff !important;
        background-color: #ffffff !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 12px;
        padding: 18px;
        color: #64748b !important;
    }

    .question-placeholder p {
        color: #64748b !important;
    }

    /* Markdown content */

    [data-testid="stMarkdownContainer"] {
        color: #475569;
    }

    /* Dividers */

    hr {
        border-color: var(--border) !important;
    }

    /* Footer */

    .footer-note {
        color: #94a3b8 !important;
        text-align: center;
        font-size: 0.8rem;
        padding-top: 8px;
    }

    /* Force Streamlit message strips (info, warning, success, error) to stay light. */
    div[data-testid="stAlert"],
    div[data-testid="stAlert"] > div,
    div[data-testid="stAlert"] > div > div,
    div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] {
        background: #eff6ff !important;
        background-color: #eff6ff !important;
        color: #1e3a8a !important;
        border-color: #bfdbfe !important;
    }

    div[data-testid="stAlert"] p,
    div[data-testid="stAlert"] span,
    div[data-testid="stAlert"] label {
        color: #1e3a8a !important;
    }

    /* Mobile */

    @media (max-width: 768px) {
        [data-testid="stMainBlockContainer"] {
            padding: 1rem 0.85rem 2rem 0.85rem;
        }

        .hero {
            padding: 20px;
        }

        .app-card {
            min-height: auto;
        }
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def navigate_to(destination):
    st.session_state.navigation = destination
    st.rerun()


def page_header(title, description):
    st.title(title)

    st.markdown(
        f'<p class="section-subtitle">{description}</p>',
        unsafe_allow_html=True,
    )


def show_dashboard_card(icon, title, description):
    st.markdown(
        f"""
        <div class="app-card">
            <div class="card-icon">{icon}</div>
            <h3>{title}</h3>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def extract_score(feedback):
    """Return an AI evaluation score from 0 to 10, or None if absent."""
    if not feedback:
        return None

    patterns = (
        r"Overall\s+Score\s*[:\-]?\s*(10(?:\.0+)?|[0-9](?:\.[0-9]+)?)\s*/\s*10",
        r"\b(10(?:\.0+)?|[0-9](?:\.[0-9]+)?)\s*/\s*10\b",
        r"Overall\s+Score\s*[:\-]?\s*(10(?:\.0+)?|[0-9](?:\.[0-9]+)?)\s+out\s+of\s+10",
    )
    for pattern in patterns:
        match = re.search(pattern, feedback, re.IGNORECASE)
        if match:
            score = float(match.group(1))
            if 0 <= score <= 10:
                return score
    return None


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:

    st.title("🎯 ResumeAI")
    st.caption("YOUR PERSONAL INTERVIEW COACH")

    st.divider()
    st.caption("WORKSPACE")

    pages = {
    "🏠 Dashboard": "Dashboard",
    "📄 Resume Analyzer": "Resume Analyzer",
    "📋 Resume Review": "Resume Review",
    "🎤 Interview Practice": "Interview Practice",
    "✍️ Answer Practice": "Answer Practice",
    "📚 Saved Resumes": "Saved Resumes",
    "📝 Practice History": "Practice History",
}

    for label, destination in pages.items():

        if st.button(
            label,
            key=f"nav_{destination}",
            use_container_width=True,
            type=(
                "primary"
                if st.session_state.navigation == destination
                else "secondary"
            ),
        ):
            navigate_to(destination)

    st.divider()

    st.markdown("**AI-POWERED CAREER PREPARATION**")
    st.caption("Analyze. Practice. Improve.")

    page = st.session_state.navigation


# =========================================================
# DASHBOARD
# =========================================================

if page == "Dashboard":

    st.markdown(
        """
        <div class="hero">
            <div class="eyebrow">
                YOUR CAREER PREPARATION WORKSPACE
            </div>
            <h2>
                Prepare smarter. Interview with confidence.
            </h2>
            <p>
                Turn your resume into a clear professional profile
                and practise interview questions tailored to your experience.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    page_header(
        "Dashboard",
        "Everything you need to prepare for your next opportunity.",
    )

    saved_resumes = get_all_resumes()
    resume_count = len(saved_resumes)
    resume_loaded = bool(st.session_state.resume_text)

    metric1, metric2, metric3 = st.columns(3)

    with metric1:
        st.metric("Saved resumes", resume_count)

    with metric2:
        st.metric(
            "Resume loaded",
            "Yes" if resume_loaded else "No",
        )

    with metric3:

        generated_count = sum(
            bool(st.session_state[key])
            for key in (
                "technical_questions",
                "project_questions",
                "hr_questions",
            )
        )

        st.metric("Question sets generated", generated_count)

    # Interview performance statistics
    st.markdown("### 📈 Interview Performance")

    try:
        practice_history = get_practice_history()
        scored_attempts = []
        for record in practice_history:
            history_id, question, candidate_answer, feedback, created_at, category = record
            score = extract_score(feedback)
            if score is not None:
                scored_attempts.append({
                    "attempt": history_id,
                    "date": str(created_at),
                    "score": score,
                    "category": category or "General",
                })

        total_attempts = len(practice_history)
        practice_scores = [item["score"] for item in scored_attempts]
        stat1, stat2, stat3 = st.columns(3)

        with stat1:
            st.metric("Total practice attempts", total_attempts)
        with stat2:
            average_score = sum(practice_scores) / len(practice_scores) if practice_scores else 0
            st.metric("Average score", f"{average_score:.1f}/10" if practice_scores else "Not available")
        with stat3:
            best_score = max(practice_scores) if practice_scores else None
            st.metric("Best score", f"{best_score:.1f}/10" if best_score is not None else "Not available")

        if total_attempts == 0:
            st.info("Complete an interview answer evaluation to start tracking your performance.")
        elif not practice_scores:
            st.caption("Your attempts are saved. Scores will appear when feedback contains a score such as Overall Score: 8/10.")
        else:
            # Database returns newest first; reverse so the chart reads oldest to newest.
            chart_data = [{"Attempt": index, "Score": item["score"]}
                          for index, item in enumerate(reversed(scored_attempts), start=1)]
            st.markdown("#### 📊 Score Progress")
            st.line_chart(chart_data, x="Attempt", y="Score")

            category_scores = {}
            for item in scored_attempts:
                category_scores.setdefault(item["category"], []).append(item["score"])
            st.markdown("#### 🎯 Performance by Question Category")
            category_columns = st.columns(max(1, len(category_scores)))
            for column, (category, scores) in zip(category_columns, category_scores.items()):
                with column:
                    st.metric(f"{category} average", f"{sum(scores) / len(scores):.1f}/10", f"{len(scores)} attempts")

            latest_score = scored_attempts[0]["score"]
            if latest_score >= 8:
                st.success("Strong latest performance. Keep practising to maintain consistency.")
            elif latest_score >= 6:
                st.info("Good progress. Review the improvement points in your latest feedback and practise again.")
            else:
                st.warning("Focus on the missing points and clarity in your latest feedback, then retry the question.")

    except Exception as error:
        st.warning(f"Could not load interview performance statistics: {error}")

    st.markdown("### Quick access")

    st.markdown(
        '<p class="section-subtitle">'
        'Choose what you want to work on.'
        '</p>',
        unsafe_allow_html=True,
    )

    left, right = st.columns(2, gap="medium")

    with left:

        show_dashboard_card(
            "📄",
            "Resume Analyzer",
            "Upload a PDF, extract its content, and get AI feedback "
            "on your skills, projects, education and experience.",
        )

        if st.button(
            "Open Resume Analyzer →",
            key="go_analyzer",
            use_container_width=True,
        ):
            navigate_to("Resume Analyzer")

    with right:

        show_dashboard_card(
            "🎤",
            "Interview Practice",
            "Generate technical, project-based and HR questions "
            "from your resume, with adjustable difficulty.",
        )

        if st.button(
            "Open Interview Practice →",
            key="go_practice",
            use_container_width=True,
        ):
            navigate_to("Interview Practice")

    left, right = st.columns(2, gap="medium")

    with left:

        show_dashboard_card(
            "📚",
            "Saved Resumes",
            "Review previously saved resumes and remove records "
            "you no longer need.",
        )

        if st.button(
            "View Saved Resumes →",
            key="go_saved",
            use_container_width=True,
        ):
            navigate_to("Saved Resumes")

    with right:

        show_dashboard_card(
            "✨",
            "Your preparation status",
            (
                "Your resume is ready for interview practice."
                if resume_loaded
                else "Upload and extract a resume to begin generating "
                     "personalized interview questions."
            ),
        )

        if st.button(
            "Continue Preparation →",
            key="go_continue",
            use_container_width=True,
        ):
            navigate_to(
                "Interview Practice"
                if resume_loaded
                else "Resume Analyzer"
            )


# =========================================================
# RESUME ANALYZER
# =========================================================

elif page == "Resume Analyzer":

    page_header(
        "📄 Resume Analyzer",
        "Upload your resume and review an AI-generated professional profile.",
    )

    st.markdown("### Candidate information")

    candidate_name = st.text_input(
        "Full name",
        value=st.session_state.candidate_name,
        placeholder="Enter your full name",
        key="candidate_name_input",
    )

    st.session_state.candidate_name = candidate_name

    st.markdown("### Upload resume")

    uploaded_file = st.file_uploader(
        "Choose your resume (PDF)",
        type=["pdf"],
        help="Upload a text-based PDF resume.",
        key="resume_pdf_upload",
    )

    if uploaded_file is not None:

        if st.button(
            "Extract Resume Text",
            key="extract_resume",
            use_container_width=True,
        ):

            try:

                extracted_text = extract_text_from_pdf(uploaded_file)

                if extracted_text.strip():

                    st.session_state.resume_text = extracted_text

                    st.session_state.analysis = ""
                    st.session_state.technical_questions = ""
                    st.session_state.project_questions = ""
                    st.session_state.hr_questions = ""

                    st.success("Resume text extracted successfully.")
                    navigate_to("Resume Review")

                else:

                    st.error(
                        "No readable text was found. Please upload a "
                        "text-based PDF rather than a scanned image."
                    )

            except Exception as error:

                st.error(f"Could not read the PDF: {error}")

    if st.session_state.resume_text:

        st.success("A resume is already loaded.")

        if st.button(
            "Continue to Resume Review →",
            key="continue_to_resume_review",
            use_container_width=True,
        ):
            navigate_to("Resume Review")

    else:

        st.info(
            "Upload a PDF and select **Extract Resume Text** to begin."
        )


# =========================================================
# RESUME REVIEW
# =========================================================

elif page == "Resume Review":

    page_header(
        "📋 Resume Review",
        "Review the extracted resume text and generate your AI-powered resume analysis.",
    )

    if st.button(
        "← Back to Resume Upload",
        key="back_to_resume_upload",
    ):
        navigate_to("Resume Analyzer")

    if not st.session_state.resume_text:

        st.warning("Upload and extract a resume before opening this page.")

        if st.button("Go to Resume Analyzer →", key="review_go_analyzer"):
            navigate_to("Resume Analyzer")

    else:

        st.markdown("### Extracted resume content")

        st.text_area(
            "Review the extracted text",
            value=st.session_state.resume_text,
            height=260,
            key="extracted_resume_preview",
        )

        analyze_col, save_col = st.columns(2)

        with analyze_col:

            if st.button(
                "🤖 Analyze My Resume",
                key="analyze_resume",
                use_container_width=True,
            ):

                try:

                    with st.spinner("AI is analyzing your resume..."):

                        result = analyze_resume(
                            st.session_state.resume_text
                        )

                    st.session_state.analysis = result
                    st.success("Resume analysis completed.")

                except Exception as error:

                    st.error(f"Analysis failed: {error}")

        with save_col:

            if st.button(
                "💾 Save Resume",
                key="save_resume",
                use_container_width=True,
            ):

                if not st.session_state.candidate_name.strip():

                    st.warning(
                        "Enter your name on the Resume Analyzer page before saving."
                    )

                else:

                    try:

                        save_resume(
                            st.session_state.candidate_name.strip(),
                            st.session_state.resume_text,
                        )

                        st.success("Resume saved successfully.")

                    except Exception as error:

                        st.error(f"Could not save the resume: {error}")

        if st.session_state.analysis:

            st.divider()
            st.markdown("### 🤖 AI Resume Analysis")
            st.markdown(st.session_state.analysis)


# =========================================================
# INTERVIEW PRACTICE
# =========================================================

elif page == "Interview Practice":

    page_header(
        "🎤 Interview Practice",
        "Generate interview questions based on the resume you extracted.",
    )

    if not st.session_state.resume_text:

        st.warning(
            "You need to extract a resume before generating "
            "personalized interview questions."
        )

        if st.button(
            "Go to Resume Analyzer →",
            key="practice_go_analyzer",
        ):
            navigate_to("Resume Analyzer")

    else:

        settings_col, info_col = st.columns([1, 2])

        with settings_col:

            difficulty = st.selectbox(
                "Difficulty level",
                ["Easy", "Medium", "Hard"],
                index=1,
                key="question_difficulty",
            )

        with info_col:

            show_dashboard_card(
                "⚙️",
                "Question generation",
                "Each category is generated separately. Choose a "
                "category below to control which AI request runs.",
            )

        st.markdown("### Choose a question category")

        col1, col2, col3 = st.columns(3, gap="small")

        with col1:

            show_dashboard_card(
                "💻",
                "Technical",
                "Programming, tools, concepts and problem-solving.",
            )

            if st.button(
                "Generate Technical",
                key="generate_technical",
                use_container_width=True,
            ):

                try:

                    with st.spinner("Generating technical questions..."):

                        result = generate_technical_questions(
                            st.session_state.resume_text,
                            difficulty=difficulty,
                        )

                    st.session_state.technical_questions = result

                except Exception as error:

                    st.error(
                        f"Technical question generation failed: {error}"
                    )

        with col2:

            show_dashboard_card(
                "🚀",
                "Projects",
                "Architecture, implementation, challenges and decisions.",
            )

            if st.button(
                "Generate Project",
                key="generate_project",
                use_container_width=True,
            ):

                try:

                    with st.spinner("Generating project questions..."):

                        result = generate_project_questions(
                            st.session_state.resume_text
                        )

                    st.session_state.project_questions = result

                except Exception as error:

                    st.error(
                        f"Project question generation failed: {error}"
                    )

        with col3:

            show_dashboard_card(
                "🤝",
                "HR",
                "Behavioral questions, teamwork and career goals.",
            )

            if st.button(
                "Generate HR",
                key="generate_hr",
                use_container_width=True,
            ):

                try:

                    with st.spinner("Generating HR questions..."):

                        result = generate_hr_questions(
                            st.session_state.resume_text
                        )

                    st.session_state.hr_questions = result

                except Exception as error:

                    st.error(f"HR question generation failed: {error}")

        st.divider()
        st.markdown("### Generated questions")

        if st.session_state.technical_questions:

            with st.expander(
                "💻 Technical interview questions",
                expanded=True,
            ):

                st.markdown(st.session_state.technical_questions)

        if st.session_state.project_questions:

            with st.expander(
                "🚀 Project-based interview questions",
                expanded=False,
            ):

                st.markdown(st.session_state.project_questions)

        if st.session_state.hr_questions:

            with st.expander(
                "🤝 HR interview questions",
                expanded=False,
            ):

                st.markdown(st.session_state.hr_questions)

        if not any(
            [
                st.session_state.technical_questions,
                st.session_state.project_questions,
                st.session_state.hr_questions,
            ]
        ):

            st.markdown(
                """
                <div class="question-placeholder">
                    Generated questions will appear here.
                    Select a category above to start.
                </div>
                """,
                unsafe_allow_html=True,
            )

        if any(
            [
                st.session_state.technical_questions,
                st.session_state.project_questions,
                st.session_state.hr_questions,
            ]
        ):
            st.divider()
            st.info(
                "Question generation is complete. Continue to the next page "
                "when you are ready to practise your answers."
            )

            if st.button(
                "Continue to Answer Practice →",
                key="go_answer_practice",
                use_container_width=True,
            ):
                navigate_to("Answer Practice")


elif page == "Answer Practice":

    page_header(
        "📝 Practice Your Answers",
        "Choose an interview question, write your answer, and get AI feedback. "
        "You can generate a sample answer whenever you need help.",
    )

    if st.button(
        "← Back to Interview Questions",
        key="back_to_interview_questions",
    ):
        navigate_to("Interview Practice")

    if not st.session_state.resume_text:
        st.warning("Extract a resume before practising interview answers.")

        if st.button("Go to Resume Analyzer →", key="answer_go_analyzer"):
            navigate_to("Resume Analyzer")

    else:
        question_category = st.selectbox(
            "Choose question category",
            ["Technical", "Projects", "HR"],
            key="answer_category",
        )

        question_text = {
            "Technical": st.session_state.technical_questions,
            "Projects": st.session_state.project_questions,
            "HR": st.session_state.hr_questions,
        }[question_category]

        if question_text:
            questions = [
                line.strip()
                for line in question_text.splitlines()
                if re.match(r"^\s*\d+\s*[.)]\s+", line)
            ]

            if questions:
                selected_question = st.selectbox(
                    "Select an interview question",
                    questions,
                    key="selected_interview_question",
                )

                st.markdown("### 🎯 Interview Question")
                st.info(selected_question)

                question_identity = f"{question_category}::{selected_question}"

                # Reset sample answer and evaluation when the question changes.
                if st.session_state.answered_question != question_identity:
                    st.session_state.sample_answer = ""
                    st.session_state.answer_feedback = ""
                    st.session_state.answered_question = question_identity
                    st.session_state.candidate_answer_input = ""

                st.markdown("### ✍️ Your Answer")
                st.caption(
                    "Try answering in your own words. If you are unsure, "
                    "generate a sample answer below and use it as a reference."
                )

                if st.button(
                    "🤖 Generate Sample Answer",
                    key="generate_sample_answer_button",
                    use_container_width=True,
                ):
                    try:
                        with st.spinner("Generating your sample answer..."):
                            answer = generate_sample_answer(
                                selected_question,
                                st.session_state.resume_text,
                            )

                        st.session_state.sample_answer = answer
                        st.success("Sample answer generated successfully.")

                    except Exception as error:
                        st.error(f"Answer generation failed: {error}")

                if st.session_state.sample_answer:
                    with st.expander("🤖 View Sample Answer", expanded=True):
                        st.markdown(st.session_state.sample_answer)
                        if st.button(
                            "Use Sample Answer in My Response",
                            key="use_sample_answer_button",
                            use_container_width=True,
                        ):
                            st.session_state.candidate_answer_input = (
                                st.session_state.sample_answer
                            )
                            st.rerun()

                candidate_answer = st.text_area(
                    "Write your answer to this interview question",
                    placeholder="Type your answer here, or use the sample answer as a starting point...",
                    height=180,
                    key="candidate_answer_input",
                )

                if st.button(
                    "Evaluate My Answer",
                    key="evaluate_my_answer",
                    use_container_width=True,
                ):
                    if not candidate_answer.strip():
                        st.warning(
                            "Please write your answer or generate and use the sample answer first."
                        )
                    else:
                        try:
                            with st.spinner("AI is evaluating your answer..."):
                                feedback = evaluate_interview_answer(
                                    selected_question,
                                    candidate_answer,
                                    st.session_state.resume_text,
                                )

                            st.session_state.answer_feedback = feedback

                            save_practice_history(
                                selected_question,
                                candidate_answer,
                                feedback,
                                category=question_category,
                            )

                            st.success(
                                "Your answer has been evaluated and saved!"
                            )

                        except Exception as error:
                            st.error(f"Answer evaluation failed: {error}")

                if st.session_state.answer_feedback:
                    st.divider()
                    st.markdown("### 📊 AI Evaluation")
                    st.markdown(st.session_state.answer_feedback)

            else:
                st.info("No numbered questions found in this category.")

        else:
            st.info("Generate questions in this category first.")

# =========================================================
# PRACTICE HISTORY
# =========================================================

elif page == "Practice History":

    page_header(
        "📝 Practice History",
        "Review, filter, export, and manage your previous interview attempts.",
    )

    try:
        history = get_practice_history()
        st.metric("Total practice attempts", len(history))

        if not history:
            st.info("No practice history found. Evaluate an answer first.")
        else:
            # Build filters from saved records.
            categories = sorted({(record[5] or "General") for record in history})
            filter_col, search_col = st.columns([1, 2])
            with filter_col:
                selected_category = st.selectbox("Filter by category", ["All"] + categories)
            with search_col:
                search_text = st.text_input("Search questions or answers", placeholder="Type a keyword...")

            filtered_history = []
            for record in history:
                history_id, question, candidate_answer, feedback, created_at, category = record
                category = category or "General"
                searchable = f"{question} {candidate_answer} {feedback}".lower()
                if selected_category != "All" and category != selected_category:
                    continue
                if search_text.strip() and search_text.strip().lower() not in searchable:
                    continue
                filtered_history.append(record)

            # Export the currently filtered records as CSV.
            output = io.StringIO()
            writer = csv.writer(output)
            writer.writerow(["ID", "Date", "Category", "Question", "Candidate Answer", "AI Feedback", "Score / 10"])
            for record in filtered_history:
                history_id, question, candidate_answer, feedback, created_at, category = record
                writer.writerow([history_id, created_at, category, question, candidate_answer, feedback, extract_score(feedback)])

            st.download_button(
                "⬇️ Download filtered practice report (CSV)",
                data=output.getvalue().encode("utf-8-sig"),
                file_name="resumeai_practice_report.csv",
                mime="text/csv",
                use_container_width=True,
            )

            st.caption(f"Showing {len(filtered_history)} of {len(history)} attempts.")
            if not filtered_history:
                st.info("No attempts match these filters.")
            else:
                for record in filtered_history:
                    history_id, question, candidate_answer, feedback, created_at, category = record
                    score = extract_score(feedback)
                    score_label = f" · Score: {score:.1f}/10" if score is not None else " · Score unavailable"
                    with st.expander(f"{category or 'General'} · Practice #{history_id} · {created_at}{score_label}"):
                        st.markdown("**Interview Question**")
                        st.write(question)
                        st.markdown("**Your Answer**")
                        st.write(candidate_answer)
                        st.markdown("**AI Evaluation**")
                        st.markdown(feedback)
                        if st.button("🗑️ Delete this attempt", key=f"delete_practice_{history_id}"):
                            delete_practice_history(history_id)
                            st.success("Practice attempt deleted.")
                            st.rerun()

    except Exception as error:
        st.error(f"Could not load practice history: {error}")


# =========================================================
# SAVED RESUMES
# =========================================================

elif page == "Saved Resumes":

    page_header(
        "📚 Saved Resumes",
        "Review and manage the resumes stored in your local database.",
    )

    try:

        resumes = get_all_resumes()

    except Exception as error:

        resumes = []
        st.error(f"Could not load saved resumes: {error}")

    st.metric("Total saved resumes", len(resumes))

    if not resumes:

        st.info(
            "No saved resumes yet. Upload and save a resume first."
        )

    else:

        for resume in resumes:

            resume_id, resume_name, resume_text = resume

            with st.expander(
                f"👤 {resume_name} · Resume ID: {resume_id}",
                expanded=False,
            ):

                st.text_area(
                    "Resume content",
                    value=resume_text,
                    height=180,
                    key=f"saved_resume_content_{resume_id}",
                )

                if st.button(
                    "🗑️ Delete this resume",
                    key=f"delete_resume_{resume_id}",
                ):

                    try:

                        delete_resume(resume_id)

                        st.success("Resume deleted.")
                        st.rerun()

                    except Exception as error:

                        st.error(
                            f"Could not delete resume: {error}"
                        )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown(
    """
    <div class="footer-note">
        ResumeAI Coach · AI-powered resume analysis and interview preparation
    </div>
    """,
    unsafe_allow_html=True,
)
