import streamlit as st
from resume_parser import (
    extract_text_from_pdf, extract_text_from_docx,
    preprocess, get_keywords, calculate_match, build_optimized_resume
)

st.set_page_config(page_title="ATS Resume Checker", layout="wide")

# ---- Theme (Palette: #8DBCC7, #A4CCD9, #C4E1E6, #EBFFD8) ----
PRIMARY = "#8DBCC7"
BG = "#EBFFD8"
SECONDARY = "#C4E1E6"
TEXT = "#3C3D37"

st.markdown(f"""
<style>
    .stApp {{ background-color: {BG}; color: {TEXT}; }}
    .stButton>button {{
        background-color: {PRIMARY}; color: {BG};
        border-radius: 10px; padding: .6rem 1.1rem; border: none;
        font-weight: 600;
    }}
    .stButton>button:hover {{ background-color: {SECONDARY}; color: {TEXT}; }}
    .stTextArea textarea {{ background-color: {SECONDARY}; color: {TEXT}; border-radius: 10px; }}
    .stFileUploader div {{ color: {TEXT}; }}
    .stMetric label {{ color: {TEXT}; }}
</style>
""", unsafe_allow_html=True)

st.title(" ATS Resume Checker")
st.caption("Upload your resume + job description → get ATS score, keywords & optimized resume")

# ---- Inputs ----
col1, col2 = st.columns(2)
with col1:
    resume_file = st.file_uploader("Upload Resume (PDF or DOCX)", type=["pdf","docx"])
with col2:
    jd_input = st.text_area("Paste Job Description", height=220, placeholder="Paste the JD here...")

run = st.button(" Analyze Resume")

if run:
    if resume_file is None or not jd_input.strip():
        st.error("Please upload a resume and paste the job description.")
    else:
        # Extract Resume Text
        try:
            if resume_file.type == "application/pdf":
                resume_text = extract_text_from_pdf(resume_file.read())
            else:
                resume_text = extract_text_from_docx(resume_file.read())
        except Exception as e:
            st.error(f"Couldn't read the resume file: {e}")
            st.stop()

        # Preprocess & Keywords
        resume_tokens = preprocess(resume_text)
        jd_tokens = preprocess(jd_input)

        resume_keywords = get_keywords(resume_tokens)
        jd_keywords = get_keywords(jd_tokens)

        score, matched, missing = calculate_match(resume_keywords, jd_keywords)

        # ---- Results ----
        st.subheader("📊 ATS Match Result")
        st.metric(label="ATS Score", value=f"{score:.2f}%")

        c1, c2 = st.columns(2)
        with c1:
            st.write("✅ Matched Keywords")
            st.write(", ".join(sorted(matched)) if matched else "None")

        with c2:
            st.write("❌ Missing Keywords")
            st.write(", ".join(sorted(missing)) if missing else "None")

        if missing:
            st.info("💡 Suggestions: Add these keywords to your resume → " + ", ".join(sorted(missing)))

            # ✅ Always define docx_bytes and directly show download button
            docx_bytes = build_optimized_resume(resume_text, sorted(missing))
            st.download_button(
                label="⬇️ Download Optimized Resume",
                data=docx_bytes,
                file_name="optimized_resume.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
