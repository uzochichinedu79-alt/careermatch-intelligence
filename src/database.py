
"""
Database operations for the Explainable Job Match Analyzer.
"""

import sqlite3
import json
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


def search_jobs(search_term):
    """Search saved jobs by title, company, or description."""

    connection = get_connection()
    cursor = connection.cursor()

    try:
        search_term = str(search_term).strip()

        if not search_term:
            cursor.execute("""
                SELECT *
                FROM job_descriptions
                ORDER BY date_added DESC
            """)
        else:
            search_pattern = f"%{search_term}%"

            cursor.execute(
                """
                SELECT *
                FROM job_descriptions
                WHERE job_title LIKE ?
                   OR company LIKE ?
                   OR description LIKE ?
                ORDER BY date_added DESC
                """,
                (search_pattern, search_pattern, search_pattern),
            )

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()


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


def update_job(job_id, job_title, company, description):
    """Update the title, company, and description of a saved job."""

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE job_descriptions
            SET job_title = ?, company = ?, description = ?
            WHERE id = ?
            """,
            (job_title, company, description, job_id),
        )

        connection.commit()
        return cursor.rowcount > 0

    except sqlite3.Error:
        connection.rollback()
        raise

    finally:
        connection.close()


def update_job_with_requirements(
    job_id,
    job_title,
    company,
    description,
    skills,
):
    """
    Update a job and replace its extracted requirements
    in a single database transaction.
    """

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            UPDATE job_descriptions
            SET job_title = ?, company = ?, description = ?
            WHERE id = ?
            """,
            (job_title, company, description, job_id),
        )

        if cursor.rowcount == 0:
            connection.rollback()
            return False

        cursor.execute(
            "DELETE FROM job_requirements WHERE job_id = ?",
            (job_id,),
        )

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
        raise

    finally:
        connection.close()


def delete_job(job_id):
    """Delete a job and all records associated with it."""

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM match_results WHERE job_id = ?",
            (job_id,),
        )

        cursor.execute(
            "DELETE FROM job_requirements WHERE job_id = ?",
            (job_id,),
        )

        cursor.execute(
            "DELETE FROM job_descriptions WHERE id = ?",
            (job_id,),
        )

        deleted = cursor.rowcount > 0

        connection.commit()
        return deleted

    except sqlite3.Error:
        connection.rollback()
        raise

    finally:
        connection.close()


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


def save_match_result(job_id, report):
    """Save a job match report to the database."""

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO match_results (
                job_id,
                match_score,
                matched_skills,
                missing_skills
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                job_id,
                report["match_score"],
                json.dumps(report["matched_skills"]),
                json.dumps(report["missing_skills"]),
            ),
        )

        connection.commit()
        return cursor.lastrowid

    except (sqlite3.Error, KeyError, TypeError):
        connection.rollback()
        return None

    finally:
        connection.close()


def get_match_history():
    """Retrieve saved match reports with their job details."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            match_results.id,
            match_results.job_id,
            match_results.match_score,
            match_results.matched_skills,
            match_results.missing_skills,
            match_results.analysis_date,
            job_descriptions.job_title,
            job_descriptions.company
        FROM match_results
        INNER JOIN job_descriptions
            ON match_results.job_id = job_descriptions.id
        ORDER BY match_results.analysis_date DESC,
                 match_results.id DESC
    """)

    history = []

    for row in cursor.fetchall():
        result = dict(row)
        result["matched_skills"] = json.loads(
            result["matched_skills"] or "[]"
        )
        result["missing_skills"] = json.loads(
            result["missing_skills"] or "[]"
        )
        history.append(result)

    connection.close()

    return history


def delete_all_match_history():
    """Delete all saved match results without affecting jobs or skills."""

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("DELETE FROM match_results")
        deleted_count = cursor.rowcount

        connection.commit()
        return deleted_count

    except sqlite3.Error:
        connection.rollback()
        raise

    finally:
        connection.close()
