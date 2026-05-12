import json
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Load skills database — used for skill coverage scoring
SKILLS_DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'skills_database.json')

try:
    with open(SKILLS_DB_PATH, 'r') as f:
        SKILLS_DB = json.load(f)
    ALL_SKILLS = SKILLS_DB.get('all_skills', [])
except FileNotFoundError:
    # Fallback list if file not found
    ALL_SKILLS = [
        'python', 'java', 'javascript', 'sql', 'machine learning', 'deep learning',
        'pandas', 'numpy', 'scikit-learn', 'tensorflow', 'pytorch', 'keras',
        'nlp', 'data analysis', 'data visualization', 'tableau', 'power bi',
        'docker', 'kubernetes', 'aws', 'azure', 'git', 'rest api', 'flask', 'fastapi',
        'react', 'nodejs', 'mongodb', 'postgresql', 'mysql', 'excel', 'r', 'scala',
        'spark', 'hadoop', 'airflow', 'linux', 'agile', 'scrum', 'jira',
    ]


class ATSScorer:
    """
    Computes an ATS compatibility score for a resume vs job description.

    Scoring formula (weights based on real ATS behavior):
    - Keyword Match  : 40%  (TF-IDF cosine similarity)
    - Skill Coverage : 35%  (matched skills from database)
    - Resume Format  : 25%  (presence of key sections/info)

    Total score is 0–100.
    """

    def compute_score(self, resume_text: str, jd_text: str) -> dict:
        """
        Compute the full ATS score and return a breakdown.

        Args:
            resume_text : Raw text extracted from the resume PDF
            jd_text     : Job description text

        Returns:
            dict with total_score, component scores, matched_skills, missing_skills
        """
        keyword_score = self._keyword_match_score(resume_text, jd_text)
        skill_score, matched_skills, missing_skills = self._skill_coverage_score(resume_text, jd_text)
        format_score = self._format_score(resume_text)

        # Weighted total
        total = round(
            keyword_score * 0.40 +
            skill_score   * 0.35 +
            format_score  * 0.25,
            1
        )

        return {
            'total_score':    total,
            'keyword_score':  keyword_score,
            'skill_score':    skill_score,
            'format_score':   format_score,
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
        }

    def _keyword_match_score(self, resume_text: str, jd_text: str) -> float:
        """
        Compute similarity between resume and JD using TF-IDF cosine similarity.
        Score range: 0–100.
        """
        try:
            vectorizer = TfidfVectorizer(stop_words='english', min_df=1)
            vectors = vectorizer.fit_transform([resume_text, jd_text])
            similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
            return round(similarity * 100, 1)
        except Exception:
            return 0.0

    def _skill_coverage_score(self, resume_text: str, jd_text: str):
        """
        Find skills mentioned in the JD, check how many the resume has.
        Returns: (score, matched_skills_list, missing_skills_list)
        """
        resume_lower = resume_text.lower()
        jd_lower = jd_text.lower()

        # Skills mentioned in job description
        jd_skills = {skill for skill in ALL_SKILLS if skill.lower() in jd_lower}

        # Skills the candidate has (also present in resume)
        resume_skills = {skill for skill in ALL_SKILLS if skill.lower() in resume_lower}

        matched = jd_skills & resume_skills
        missing = jd_skills - resume_skills

        if len(jd_skills) == 0:
            score = 50.0  # Can't penalize if JD doesn't list skills
        else:
            score = round((len(matched) / len(jd_skills)) * 100, 1)

        return score, sorted(list(matched)), sorted(list(missing))

    def _format_score(self, resume_text: str) -> float:
        """
        Score the resume format using simple heuristics.
        Checks for presence of key sections and contact information.
        Score range: 0–100.
        """
        score = 40.0  # Base score
        text_lower = resume_text.lower()

        checks = {
            '@' in resume_text:                     10,   # Has email
            'experience' in text_lower:             10,   # Has experience section
            'education' in text_lower:              10,   # Has education section
            'skill' in text_lower:                  10,   # Has skills section
            len(resume_text) > 500:                 10,   # Sufficient content
            len(resume_text.split('\n')) > 20:      10,   # Multi-line (structured)
        }

        for condition, points in checks.items():
            if condition:
                score += points

        return min(score, 100.0)
