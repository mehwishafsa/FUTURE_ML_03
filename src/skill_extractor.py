import re


# Comprehensive list of tech and business skills for extraction
SKILL_KEYWORDS = [
    # Programming Languages
    'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'go', 'rust',
    'swift', 'kotlin', 'php', 'ruby', 'scala', 'r', 'matlab',

    # Data Science & ML
    'machine learning', 'deep learning', 'nlp', 'natural language processing',
    'computer vision', 'data science', 'data analysis', 'statistical analysis',
    'scikit-learn', 'sklearn', 'tensorflow', 'pytorch', 'keras', 'xgboost',
    'pandas', 'numpy', 'scipy', 'matplotlib', 'seaborn', 'plotly',

    # Cloud & DevOps
    'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'ansible',
    'ci/cd', 'jenkins', 'github actions', 'linux', 'bash',

    # Databases
    'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch',
    'sqlite', 'oracle', 'cassandra',

    # Web Development
    'react', 'angular', 'vue', 'nodejs', 'express', 'django', 'flask',
    'fastapi', 'rest api', 'graphql', 'html', 'css',

    # Tools & Platforms
    'git', 'github', 'jira', 'confluence', 'tableau', 'power bi', 'excel',
    'spark', 'hadoop', 'airflow', 'kafka',

    # Soft / Business Skills
    'agile', 'scrum', 'project management', 'communication', 'leadership',
    'problem solving', 'teamwork',
]


class SkillExtractor:
    """
    Extracts skills from text using keyword matching.

    In a production system, this would use spaCy's NER model.
    This implementation uses a curated keyword list for reliability
    without requiring a large language model download.
    """

    def extract(self, text: str) -> list:
        """
        Find all skills from the keyword list that appear in the text.
        Returns a sorted list of matched skill strings.
        """
        text_lower = text.lower()
        found = []

        for skill in SKILL_KEYWORDS:
            # Use word boundary matching to avoid partial matches
            # e.g., 'r' should not match inside 'react'
            if re.search(r'\b' + re.escape(skill) + r'\b', text_lower):
                found.append(skill)

        return sorted(found)

    def extract_from_section(self, sections: dict) -> list:
        """
        Extract skills specifically from the skills section of a resume.
        Falls back to full text if skills section is empty.
        """
        skills_text = sections.get('skills', '')

        if len(skills_text.strip()) > 20:
            return self.extract(skills_text)

        # Combine all sections if skills section not found
        all_text = ' '.join(sections.values())
        return self.extract(all_text)
