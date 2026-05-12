import streamlit as st
import pandas as pd
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.resume_parser import ResumeParser
from src.ats_scorer import ATSScorer
from src.skill_extractor import SkillExtractor

st.set_page_config(page_title="RecruitAI — Resume Screener", page_icon="📄", layout="wide")

st.title("📄 AI Resume Screening & Candidate Ranking System")
st.markdown("*ATS-powered candidate ranking for modern recruiters — upload resumes, paste a job description, get instant rankings.*")

parser = ResumeParser()
scorer = ATSScorer()
extractor = SkillExtractor()

# ---- Sidebar: Job Description ----
with st.sidebar:
    st.header("📋 Job Description")
    jd_text = st.text_area(
        "Paste the job description here:",
        height=300,
        placeholder="e.g. We are looking for a Python developer with experience in machine learning, pandas, scikit-learn, and REST APIs..."
    )
    st.markdown("---")
    uploaded_resumes = st.file_uploader(
        "📎 Upload Resumes (PDF)",
        type=["pdf"],
        accept_multiple_files=True,
        help="Upload one or multiple PDF resumes"
    )

# ---- Main Content ----
if uploaded_resumes and jd_text:
    st.subheader(f"🏆 Screening {len(uploaded_resumes)} Candidate(s)")

    results = []
    candidate_details = {}

    with st.spinner("Analyzing resumes..."):
        for resume_file in uploaded_resumes:
            # Extract text from PDF
            text = parser.extract_text(resume_file)
            email = parser.extract_email(text)
            sections = parser.extract_sections(text)

            # Compute ATS score
            score_data = scorer.compute_score(text, jd_text)

            candidate_name = resume_file.name.replace('.pdf', '').replace('_', ' ').title()

            results.append({
                'Candidate': candidate_name,
                'Email': email,
                'ATS Score': score_data['total_score'],
                'Keyword Match': f"{score_data['keyword_score']}%",
                'Skill Coverage': f"{score_data['skill_score']}%",
                'Format Score': f"{score_data['format_score']}%",
            })

            candidate_details[candidate_name] = {
                'score_data': score_data,
                'sections': sections,
                'email': email,
            }

    # Sort by ATS Score
    df = pd.DataFrame(results).sort_values('ATS Score', ascending=False).reset_index(drop=True)
    df.index += 1  # Start ranking from 1

    # Rankings Table
    st.dataframe(df, use_container_width=True)

    # Top Candidate Banner
    top = df.iloc[0]
    st.success(f"✅ Top Candidate: **{top['Candidate']}** — ATS Score: **{top['ATS Score']}** | {top['Keyword Match']} keyword match")

    st.markdown("---")
    st.subheader("🔍 Candidate Deep Dive")

    selected = st.selectbox("Select candidate to view details:", df['Candidate'].tolist())

    if selected and selected in candidate_details:
        details = candidate_details[selected]
        sd = details['score_data']

        col1, col2, col3 = st.columns(3)
        col1.metric("Overall ATS Score", f"{sd['total_score']} / 100")
        col2.metric("Matched Skills", len(sd['matched_skills']))
        col3.metric("Missing Skills", len(sd['missing_skills']))

        col_a, col_b = st.columns(2)

        with col_a:
            st.markdown("**✅ Matched Skills**")
            if sd['matched_skills']:
                for skill in sd['matched_skills']:
                    st.markdown(f"- ✅ {skill}")
            else:
                st.markdown("*No direct skill matches found*")

        with col_b:
            st.markdown("**❌ Missing Skills (Skill Gap)**")
            if sd['missing_skills']:
                for skill in sd['missing_skills']:
                    st.markdown(f"- ❌ {skill}")
            else:
                st.markdown("*No skill gaps detected — strong match!*")

        # ATS Score Breakdown
        st.markdown("---")
        st.subheader("📊 ATS Score Breakdown")
        breakdown_df = pd.DataFrame({
            'Component': ['Keyword Match (40%)', 'Skill Coverage (35%)', 'Resume Format (25%)'],
            'Score': [sd['keyword_score'], sd['skill_score'], sd['format_score']]
        })
        st.bar_chart(breakdown_df.set_index('Component'))

        # AI Recommendation
        st.markdown("---")
        st.subheader("💡 AI Hiring Recommendation")
        score = sd['total_score']
        if score >= 70:
            st.success(f"🟢 **Strong Match** (Score: {score}) — Recommend for interview. Candidate meets majority of job requirements.")
        elif score >= 50:
            st.warning(f"🟡 **Moderate Match** (Score: {score}) — Consider for phone screening. Some gaps in required skills.")
        else:
            st.error(f"🔴 **Weak Match** (Score: {score}) — Not recommended. Significant skill gaps detected.")

elif not jd_text and not uploaded_resumes:
    st.info("👈 Start by pasting a job description and uploading resume PDFs in the sidebar.")
    st.markdown("""
    ### 🏢 How This System Works

    This is an **ATS (Applicant Tracking System)** — the same type of software used by companies like
    Google, Amazon, and startups worldwide to screen resumes automatically.

    **Scoring Formula:**
    | Component | Weight | Method |
    |-----------|--------|--------|
    | Keyword Match | 40% | TF-IDF Cosine Similarity |
    | Skill Coverage | 35% | Domain Skills Database |
    | Resume Format | 25% | Heuristic Checks |

    **Instructions:**
    1. Paste a job description in the sidebar
    2. Upload one or more PDF resumes
    3. View ranked candidates with scores and skill gap analysis
    """)
