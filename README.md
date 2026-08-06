# AI Resume Screening System

A beginner-friendly resume screening app built with Python and Streamlit.

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
streamlit run app.py
```

## Project Structure

```
├── app.py                  # Main Streamlit app
├── requirements.txt        # Python packages needed
├── results.db              # SQLite database (auto-created)
└── utils/
    ├── file_reader.py      # Reads PDF and DOCX files
    ├── text_cleaner.py     # Cleans and preprocesses text
    ├── skill_extractor.py  # Extracts and compares skills
    ├── scorer.py           # TF-IDF + Cosine Similarity scoring
    └── database.py         # SQLite save/retrieve logic
```

## How It Works

1. Paste a Job Description
2. Upload one or more resumes (PDF or DOCX)
3. Click "Screen Resumes"
4. View ranked results, matching/missing skills, and charts
5. Download results as CSV
