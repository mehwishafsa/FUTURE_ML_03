# 📄 AI Resume Screening & Candidate Ranking System

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![spaCy](https://img.shields.io/badge/spaCy-3.7-09A3D5)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32-red?logo=streamlit)
![HRTech](https://img.shields.io/badge/Domain-HRTech-blueviolet)
![License](https://img.shields.io/badge/license-MIT-green)

> **HRTech-grade ATS system** — upload resumes, paste a job description, get ranked candidates with skill-gap analysis in seconds. Built to replicate core features of tools like Workday, Greenhouse, and Lever.

---

## ✨ Features

- 📥 Multi-PDF resume upload and text extraction
- 🧠 Skill extraction from curated 50+ domain skills database
- 🎯 ATS scoring engine (keyword match + skill coverage + format check)
- 🏆 Ranked candidate table with scores
- 🔍 Skill-gap analysis per candidate (matched vs missing skills)
- 💡 AI-powered hiring recommendations (Strong / Moderate / Weak match)
- 📊 ATS score breakdown bar chart

---

## 🚀 Quick Start

```bash
git clone https://github.com/mehwishafsa/FUTURE_ML_03
cd FUTURE_ML_03

python -m venv venv
source venv/bin/activate      # Mac/Linux
.\venv\Scripts\activate       # Windows

pip install -r requirements.txt

streamlit run app/main.py
```

App opens at: **http://localhost:8501**

---

## 🗂 Project Structure

```
FUTURE_ML_03/
├── app/
│   └── main.py              # Recruiter dashboard
├── src/
│   ├── resume_parser.py     # PDF extraction + section detection
│   ├── ats_scorer.py        # ATS score computation engine
│   └── skill_extractor.py   # Skill keyword extraction
├── data/
│   └── skills_database.json # 50+ domain skills list
├── models/                  # Saved models (future use)
├── requirements.txt
└── README.md
```

---

## 🏗 How ATS Scoring Works

| Component | Weight | Method |
|-----------|--------|--------|
| Keyword Match | 40% | TF-IDF Cosine Similarity |
| Skill Coverage | 35% | Keyword DB matching |
| Resume Format | 25% | Heuristic checks |

**Score Interpretation:**
- 🟢 70–100 → Strong match → Recommend for interview
- 🟡 50–69 → Moderate match → Consider for phone screen
- 🔴 0–49 → Weak match → Significant skill gaps

---

## 🏢 Real-World Business Use Case

Recruiters at growing companies receive 200–500 applications per role.
This system cuts initial screening from hours to minutes, surfacing the best
candidates based on objective ML scoring rather than manual reading.

---

## 🔮 Future Improvements

- Semantic similarity using sentence-transformers (SBERT)
- Bias detection / fairness audit module
- Interview question generator from skill gaps
- ATS Chrome extension
- LinkedIn API integration

---

## 📄 License

MIT License — see [LICENSE](LICENSE)
