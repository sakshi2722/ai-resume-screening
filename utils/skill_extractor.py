# ============================================================
# skill_extractor.py
# Extracts matching and missing skills from resume vs job description
# ============================================================

# A predefined list of common tech and soft skills
# In a real project, this could come from a database or API
KNOWN_SKILLS = [
    # Programming Languages
    "python", "java", "javascript", "typescript", "c", "c++", "c#",
    "ruby", "php", "swift", "kotlin", "go", "rust", "scala", "r",

    # Web Development
    "html", "css", "react", "angular", "vue", "nodejs", "django",
    "flask", "fastapi", "bootstrap", "jquery", "nextjs",

    # Data Science & ML
    "machine learning", "deep learning", "nlp", "data science",
    "pandas", "numpy", "scikit-learn", "tensorflow", "keras",
    "pytorch", "matplotlib", "seaborn", "plotly", "opencv",

    # Databases
    "sql", "mysql", "postgresql", "mongodb", "sqlite", "oracle",
    "redis", "cassandra", "firebase",

    # Cloud & DevOps
    "aws", "azure", "gcp", "docker", "kubernetes", "jenkins",
    "git", "github", "gitlab", "linux", "bash", "terraform",

    # Tools & Other
    "excel", "powerbi", "tableau", "figma", "jira", "agile",
    "scrum", "rest api", "graphql", "microservices",

    # Soft Skills
    "communication", "teamwork", "leadership", "problem solving",
    "critical thinking", "time management",
]


def extract_skills(text: str) -> list:
    """
    Scans text and returns a list of skills found in it.
    
    text: cleaned or raw text from resume or job description
    returns: list of skill strings found
    """
    text_lower = text.lower()  # make sure comparison is case-insensitive
    found_skills = []

    for skill in KNOWN_SKILLS:
        # check if the skill phrase exists anywhere in the text
        if skill in text_lower:
            found_skills.append(skill)

    return found_skills


def get_matching_skills(resume_skills: list, jd_skills: list) -> list:
    """
    Returns skills that appear in BOTH the resume and job description.
    """
    # set intersection — finds common elements in two lists
    return list(set(resume_skills) & set(jd_skills))


def get_missing_skills(resume_skills: list, jd_skills: list) -> list:
    """
    Returns skills required in JD but missing from the resume.
    """
    # set difference — items in jd_skills but NOT in resume_skills
    return list(set(jd_skills) - set(resume_skills))
