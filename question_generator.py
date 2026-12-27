
from ai_service import ask_gemini


def generate_technical_questions(resume_text, difficulty="Medium"):
    prompt = f"""
    You are an experienced technical interviewer.

    Analyze the following resume and generate
    10 technical interview questions.

    Candidate Resume:
    {resume_text}

    Difficulty Level: {difficulty}

    Requirements:
    1. Questions must be based on the candidate's skills.
    2. Include questions about technologies mentioned.
    3. Include practical programming questions where relevant.
    4. Avoid questions unrelated to the resume.
    5. Arrange questions in a numbered list.
    6. Do not provide answers yet.

    Generate the questions now.
    """

    return ask_gemini(prompt)


def generate_project_questions(resume_text):
    prompt = f"""
    You are an experienced software engineering interviewer.

    Analyze the projects mentioned in this resume.

    Generate 10 project-based interview questions.

    Resume:
    {resume_text}

    Requirements:
    1. Ask about project architecture.
    2. Ask why particular technologies were selected.
    3. Ask about database design.
    4. Ask about technical challenges and solutions.
    5. Ask about performance and scalability.
    6. Ask how the project could be improved.
    7. Include practical and scenario-based questions.
    8. Do not invent project details.
    9. Number the questions from 1 to 10.

    Generate questions only. Do not provide answers.
    """

    return ask_gemini(prompt)


def generate_hr_questions(resume_text):
    prompt = f"""
    You are an experienced HR interviewer.

    Analyze the candidate's resume and generate
    10 HR interview questions.

    Candidate Resume:
    {resume_text}

    Requirements:
    1. Include a self-introduction question.
    2. Ask about strengths and weaknesses.
    3. Ask about career goals.
    4. Ask about teamwork and communication.
    5. Ask about handling challenges.
    6. Include questions about education and projects.
    7. Include behavioral questions.
    8. Avoid assuming experience that is not mentioned.
    9. Number the questions from 1 to 10.

    Generate questions only. Do not provide answers.
    """

    return ask_gemini(prompt)


def generate_sample_answer(question, resume_text):
    """
    Generate a professional sample interview answer
    based on the candidate's resume.
    """

    prompt = f"""
    You are an experienced technical interview coach.

    Generate a professional sample answer for this interview question.

    Interview Question:
    {question}

    Candidate Resume:
    {resume_text}

    Requirements:
    1. Make the answer relevant to the candidate's resume.
    2. Use simple and professional language.
    3. Do not invent experience, skills, or achievements.
    4. If the resume does not contain enough information,
       clearly mention what the candidate should customize.
    5. Include important technical points where relevant.
    6. Keep the answer suitable for an actual interview.

    Provide:
    - Sample Answer
    - Important Points
    - Interview Tip
    """

    return ask_gemini(prompt)


def evaluate_interview_answer(question, candidate_answer, resume_text):
    """
    Evaluate a candidate's interview answer using AI.
    """

    prompt = f"""
    You are an experienced technical interview evaluator.

    Evaluate the candidate's answer based on the question
    and the candidate's resume.

    Interview Question:
    {question}

    Candidate's Answer:
    {candidate_answer}

    Candidate's Resume:
    {resume_text}

    Evaluate the answer using these criteria:
    1. Relevance to the question
    2. Technical accuracy
    3. Clarity and communication
    4. Practical understanding
    5. Relevance to the candidate's resume

    Provide the following, using these exact headings:

    1. Overall Score: X/10 (the first line must use this exact format, for example Overall Score: 8/10)
    2. What You Did Well
    3. Areas for Improvement
    4. Important Missing Points
    5. Improved Sample Answer

    Be honest, constructive, and beginner-friendly.
    Do not invent candidate experience or achievements.
    """

    return ask_gemini(prompt)