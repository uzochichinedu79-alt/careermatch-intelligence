
import sqlite3
from pathlib import Path

# Define the database location
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "data" / "job_match_analyzer.db"


def get_connection():
    """Create and return a database connection."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_tables():
    """Create all required database tables."""

    connection = get_connection()
    cursor = connection.cursor()

    # 1. User skills
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            skill_name TEXT NOT NULL UNIQUE,
            proficiency TEXT NOT NULL DEFAULT 'Beginner',
            date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 2. Job descriptions
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS job_descriptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_title TEXT NOT NULL,
            company TEXT,
            description TEXT NOT NULL,
            date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 3. Job requirements
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS job_requirements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER NOT NULL,
            skill_name TEXT NOT NULL,
            importance TEXT NOT NULL DEFAULT 'Preferred',
            FOREIGN KEY (job_id)
                REFERENCES job_descriptions(id)
                ON DELETE CASCADE
        )
    """)

    # 4. Match results
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS match_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER NOT NULL,
            match_score REAL NOT NULL,
            matched_skills TEXT,
            missing_skills TEXT,
            analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (job_id)
                REFERENCES job_descriptions(id)
                ON DELETE CASCADE
        )
    """)

    connection.commit()
    connection.close()


def get_tables():
    """Return all tables in the database."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
        ORDER BY name
    """)

    tables = [row["name"] for row in cursor.fetchall()]

    connection.close()

    return tables


def add_skill(skill_name, proficiency="Beginner"):
    """Add a skill to the user's profile."""

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO user_skills (skill_name, proficiency)
            VALUES (?, ?)
            """,
            (skill_name, proficiency)
        )

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        connection.close()


def get_user_skills():
    """Retrieve all skills from the user's profile."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM user_skills
        ORDER BY skill_name
    """)

    skills = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return skills


def update_skill(skill_id, skill_name, proficiency):
    """Update an existing skill."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE user_skills
        SET skill_name = ?, proficiency = ?
        WHERE id = ?
    """, (skill_name, proficiency, skill_id))

    connection.commit()
    updated = cursor.rowcount > 0
    connection.close()

    return updated


def delete_skill(skill_id):
    """Delete a skill from the user's profile."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM user_skills
        WHERE id = ?
    """, (skill_id,))

    connection.commit()
    deleted = cursor.rowcount > 0
    connection.close()

    return deleted


def add_job(job_title, company, description):
    """Save a job description to the database."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO job_descriptions
        (job_title, company, description)
        VALUES (?, ?, ?)
    """, (job_title, company, description))

    connection.commit()

    job_id = cursor.lastrowid

    connection.close()

    return job_id


def get_all_jobs():
    """Retrieve all saved job descriptions."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM job_descriptions
        ORDER BY date_added DESC
    """)

    jobs = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return jobs


def get_job_by_id(job_id):
    """Retrieve a single job using its ID."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM job_descriptions
        WHERE id = ?
    """, (job_id,))

    job = cursor.fetchone()

    connection.close()

    return dict(job) if job else None

