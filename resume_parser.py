import io
import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from PyPDF2 import PdfReader
from docx import Document
from docx.shared import Pt

# Ensure NLTK resources
def _safe_nltk_download(pkg):
    try:
        nltk.data.find(pkg)
    except LookupError:
        nltk.download(pkg.split("/")[-1], quiet=True)

_safe_nltk_download("tokenizers/punkt")
_safe_nltk_download("tokenizers/punkt_tab")
_safe_nltk_download("corpora/stopwords")

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text content from PDF bytes."""
    text = ""
    pdf = PdfReader(io.BytesIO(file_bytes))
    for page in pdf.pages:
        try:
            text += (page.extract_text() or "") + "\n"
        except Exception:
            continue
    return text

def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract text content from DOCX bytes."""
    text = ""
    doc = Document(io.BytesIO(file_bytes))
    for para in doc.paragraphs:
        text += para.text + "\n"
    return text

def preprocess(text: str):
    """Lowercase, clean, tokenize, and remove stopwords."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9+]", " ", text)
    tokens = word_tokenize(text)
    stop_words = set(stopwords.words("english"))
    tokens = [w for w in tokens if w not in stop_words and len(w) > 2]
    return tokens

def get_keywords(tokens):
    """Return unique keywords from token list."""
    return set(tokens)

def calculate_match(resume_kw: set, jd_kw: set):
    """Compare resume keywords with JD keywords and return score + matches + missing."""
    if not jd_kw:
        return 0.0, set(), set()
    matched = resume_kw.intersection(jd_kw)
    missing = jd_kw - resume_kw
    score = (len(matched) / len(jd_kw)) * 100.0
    return score, matched, missing

def build_optimized_resume(resume_text: str, keywords_to_add: list):
    """
    Create a DOCX version of resume with missing keywords appended in a section.
    Returns raw bytes for Streamlit download_button.
    """
    doc = Document()
    doc.add_heading("Optimized Resume", 0)

    # Add resume text line by line (clean paragraphs)
    for line in resume_text.split("\\n"):
        if line.strip():
            doc.add_paragraph(line.strip())

    # Add suggested keywords section
    if keywords_to_add:
        doc.add_heading("Suggested Keywords to Include", level=1)
        p = doc.add_paragraph()
        for kw in keywords_to_add:
            run = p.add_run(kw + ", ")
            run.font.bold = True
            run.font.size = Pt(11)

    # Save to memory and return as bytes
    file_stream = io.BytesIO()
    doc.save(file_stream)
    file_stream.seek(0)
    return file_stream.read()
