
"""
Skills extraction module.

Identifies technical and soft skills
from job descriptions using keyword matching.
"""

TECHNICAL_SKILLS = [
    "Python",
    "SQL",
    "Java",
    "JavaScript",
    "C++",
    "C#",
    "R",
    "Excel",
    "Power BI",
    "Tableau",
    "Machine Learning",
    "Deep Learning",
    "Artificial Intelligence",
    "Data Analysis",
    "Data Science",
    "Statistics",
    "Pandas",
    "NumPy",
    "Scikit-learn",
    "TensorFlow",
    "PyTorch",
    "Streamlit",
    "Flask",
    "Django",
    "FastAPI",
    "REST API",
    "Git",
    "GitHub",
    "Docker",
    "Kubernetes",
    "AWS",
    "Azure",
    "Google Cloud",
    "PostgreSQL",
    "MySQL",
    "SQLite",
    "MongoDB",
    "HTML",
    "CSS",
    "React",
    "Node.js",
    "Linux",
    "ETL",
    "Data Visualization",
    "Natural Language Processing",
    "Computer Vision",
]

SOFT_SKILLS = [
    "Communication",
    "Leadership",
    "Teamwork",
    "Problem Solving",
    "Critical Thinking",
    "Time Management",
    "Adaptability",
    "Creativity",
    "Attention to Detail",
    "Collaboration",
    "Project Management",
    "Analytical Thinking",
]


import re


def clean_text(text):
    """Clean and normalize job description text."""

    if not isinstance(text, str):
        raise TypeError("Job description must be a string.")

    # Convert text to lowercase
    text = text.lower()

    # Replace line breaks and tabs with spaces
    text = re.sub(r"[\n\r\t]+", " ", text)

    # Remove unnecessary special characters
    text = re.sub(r"[^\w\s+#.]", " ", text)

    # Remove extra whitespace
    text = re.sub(r"\s+", " ", text).strip()

    return text


def extract_technical_skills(text):
    """Identify technical skills in a job description."""

    cleaned_text = clean_text(text)
    found_skills = []

    for skill in TECHNICAL_SKILLS:
        pattern = r"(?<!\w)" + re.escape(skill.lower()) + r"(?!\w)"

        if re.search(pattern, cleaned_text):
            found_skills.append(skill)

    return found_skills


def extract_soft_skills(text):
    """Identify soft skills in a job description."""

    cleaned_text = clean_text(text)
    found_skills = []

    for skill in SOFT_SKILLS:
        pattern = r"(?<!\w)" + re.escape(skill.lower()) + r"(?!\w)"

        if re.search(pattern, cleaned_text):
            found_skills.append(skill)

    return found_skills


def extract_all_skills(text):
    """Extract technical and soft skills without duplicates."""

    technical = extract_technical_skills(text)
    soft = extract_soft_skills(text)

    all_skills = list(dict.fromkeys(technical + soft))

    return {
        "technical_skills": technical,
        "soft_skills": soft,
        "all_skills": all_skills
    }
