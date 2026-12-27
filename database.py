import sqlite3

DATABASE_NAME = "resume_coach.db"


def get_connection():
    return sqlite3.connect(DATABASE_NAME)


def create_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS resumes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            resume_text TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS practice_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT,
            candidate_answer TEXT,
            feedback TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            category TEXT DEFAULT 'General'
        )
    """)

    # Migrate databases created by earlier versions without losing history.
    cursor.execute("PRAGMA table_info(practice_history)")
    columns = {row[1] for row in cursor.fetchall()}
    if "category" not in columns:
        cursor.execute(
            "ALTER TABLE practice_history ADD COLUMN category TEXT DEFAULT 'General'"
        )

    connection.commit()
    connection.close()


def save_resume(name, resume_text):
    connection = get_connection()
    connection.execute(
        "INSERT INTO resumes (name, resume_text) VALUES (?, ?)",
        (name, resume_text),
    )
    connection.commit()
    connection.close()


def get_all_resumes():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM resumes ORDER BY id DESC")
    resumes = cursor.fetchall()
    connection.close()
    return resumes


def delete_resume(resume_id):
    connection = get_connection()
    connection.execute("DELETE FROM resumes WHERE id = ?", (resume_id,))
    connection.commit()
    connection.close()


def save_practice_history(question, candidate_answer, feedback, category="General"):
    connection = get_connection()
    connection.execute("""
        INSERT INTO practice_history
        (question, candidate_answer, feedback, category)
        VALUES (?, ?, ?, ?)
    """, (question, candidate_answer, feedback, category))
    connection.commit()
    connection.close()


def get_practice_history():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("""
        SELECT id, question, candidate_answer, feedback, created_at, category
        FROM practice_history
        ORDER BY created_at DESC, id DESC
    """)
    history = cursor.fetchall()
    connection.close()
    return history


def delete_practice_history(history_id):
    connection = get_connection()
    connection.execute("DELETE FROM practice_history WHERE id = ?", (history_id,))
    connection.commit()
    connection.close()


def get_practice_statistics():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM practice_history")
    total_attempts = cursor.fetchone()[0]
    cursor.execute("SELECT feedback FROM practice_history ORDER BY created_at, id")
    all_feedback = cursor.fetchall()
    connection.close()
    return total_attempts, all_feedback


if __name__ == "__main__":
    create_database()
