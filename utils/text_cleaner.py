# ============================================================
# text_cleaner.py
# Cleans and preprocesses raw text extracted from resumes
# ============================================================

import re            # re = regular expressions — finds patterns in text
import string        # string module has punctuation characters
import nltk          # Natural Language Toolkit
from nltk.corpus import stopwords        # common words like "the", "is", "and"
from nltk.stem import WordNetLemmatizer  # reduces words to their root form

# Download required NLTK data (only runs once)
nltk.download("stopwords", quiet=True)
nltk.download("wordnet", quiet=True)
nltk.download("punkt", quiet=True)
nltk.download("punkt_tab", quiet=True)
nltk.download("omw-1.4", quiet=True)

# Create a lemmatizer object — we'll reuse it every time
lemmatizer = WordNetLemmatizer()

# Get the list of English stopwords
STOP_WORDS = set(stopwords.words("english"))


def clean_text(text: str) -> str:
    """
    Takes raw text and returns cleaned, normalized text.
    
    Steps:
    1. Lowercase everything
    2. Remove punctuation and special characters
    3. Remove extra whitespace
    4. Remove stopwords
    5. Lemmatize words
    """

    # Step 1: Convert all text to lowercase
    # "Python Developer" → "python developer"
    text = text.lower()

    # Step 2: Remove anything that is NOT a letter or space
    # re.sub(pattern, replacement, text)
    # [^a-z\s] means: NOT a lowercase letter and NOT a whitespace
    text = re.sub(r"[^a-z\s]", " ", text)

    # Step 3: Remove extra spaces (multiple spaces → single space)
    text = re.sub(r"\s+", " ", text).strip()

    # Step 4: Split text into individual words (tokenization)
    words = text.split()

    # Step 5: Remove stopwords and lemmatize each word
    # Stopwords: "the", "is", "and", "in" — not useful for matching
    # Lemmatize: "running" → "run", "worked" → "work"
    cleaned_words = [
        lemmatizer.lemmatize(word)
        for word in words
        if word not in STOP_WORDS and len(word) > 1
    ]

    # Join the words back into a single string
    return " ".join(cleaned_words)
