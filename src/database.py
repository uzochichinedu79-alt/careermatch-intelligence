
"""
Database operations for the Explainable Job Match Analyzer.
"""

import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "data" / "job_match_analyzer.db"


def get_connection():
    """Create and return a database connection."""

    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def create_tables():
    """Create all application database tables."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            skill_name TEXT UNIQUE NOT NULL,
            proficiency TEXT DEFAULT 'Beginner',
            date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS job_descriptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_title TEXT NOT NULL,
            company TEXT,
            description TEXT NOT NULL,
            date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS job_requirements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER NOT NULL,
            skill_name TEXT NOT NULL,
            importance TEXT DEFAULT 'Preferred',
            FOREIGN KEY (job_id) REFERENCES job_descriptions(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS match_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER NOT NULL,
            match_score REAL,
            matched_skills TEXT,
            missing_skills TEXT,
            analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (job_id) REFERENCES job_descriptions(id)
        )
    """)

    connection.commit()
    connection.close()


def get_tables():
    """Return the names of all database tables."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
    """)

    tables = [row["name"] for row in cursor.fetchall()]

    connection.close()

    return tables


def add_skill(skill_name, proficiency="Beginner"):
    """Add a new skill to the user's profile."""

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO user_skills (skill_name, proficiency)
            VALUES (?, ?)
            """,
            (skill_name, proficiency),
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
        SELECT *
        FROM user_skills
        ORDER BY skill_name
    """)

    skills = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return skills


def update_skill(skill_id, skill_name, proficiency):
    """Update an existing user skill."""

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE user_skills
            SET skill_name = ?, proficiency = ?
            WHERE id = ?
            """,
            (skill_name, proficiency, skill_id),
        )

        connection.commit()
        return cursor.rowcount > 0

    except sqlite3.IntegrityError:
        return False

    finally:
        connection.close()


def delete_skill(skill_id):
    """Delete a skill from the user's profile."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM user_skills WHERE id = ?",
        (skill_id,),
    )

    connection.commit()
    success = cursor.rowcount > 0

    connection.close()

    return success


def add_job(job_title, company, description):
    """Save a job description and return its database ID."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO job_descriptions (job_title, company, description)
        VALUES (?, ?, ?)
        """,
        (job_title, company, description),
    )

    job_id = cursor.lastrowid

    connection.commit()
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
    """Retrieve one job description by its ID."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM job_descriptions WHERE id = ?",
        (job_id,),
    )

    job = cursor.fetchone()

    connection.close()

    return dict(job) if job else None


def save_job_requirements(job_id, skills):
    """Save extracted skills as requirements for a specific job."""

    connection = get_connection()
    cursor = connection.cursor()

    try:
        for skill in skills:
            cursor.execute(
                """
                INSERT INTO job_requirements (job_id, skill_name)
                VALUES (?, ?)
                """,
                (job_id, skill),
            )

        connection.commit()
        return True

    except sqlite3.Error:
        connection.rollback()
        return False

    finally:
        connection.close()


def get_job_requirements(job_id):
    """Retrieve all saved requirements for a specific job."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT skill_name, importance
        FROM job_requirements
        WHERE job_id = ?
        ORDER BY skill_name
        """,
        (job_id,),
    )

    requirements = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return requirements
