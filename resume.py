import streamlit as st
from docx import Document
import fitz  # PyMuPDF
import io
from transformers import pipeline

# AI model to rewrite content (you can switch to GPT if needed)
summarizer = pipeline("text2text-generation", model="facebook/bart-large-cnn")

# Extract text from PDF
def extract_text_from_pdf(uploaded_file):
    pdf_reader = fitz.open(stream=uploaded_file.read(), filetype="pdf")
    text = ""
    for page_num in range(len(pdf_reader)):
        page = pdf_reader[page_num]
        text += page.get_text()
    return text

# Extract text from Word
def extract_text_from_word(uploaded_file):
    doc = Document(uploaded_file)
    text = ""
    for para in doc.paragraphs:
        text += para.text + "\n"
    return text, doc

# AI Rewrite Function (Keep same meaning, match company requirement)
def rewrite_content_section(original_section, company_requirement):
    prompt = f"""
    You are a professional resume writer. Please rewrite the following section from a candidate's resume.
    Maintain the original meaning and details but improve the wording and add relevant keywords from the company's job requirement.
    Make sure the rewritten version fits seamlessly into the candidate's resume without changing the format.

    Company Job Requirement: {company_requirement}

    Original Section:
    {original_section}

    Rewritten Section:
    """
    response = summarizer(prompt, max_length=1024, min_length=100, do_sample=False)
    return response[0]['generated_text']

# Recreate DOCX with Rewritten Sections (keeping format same)
def create_modified_resume(original_doc, rewritten_text):
    new_doc = Document()
    rewritten_lines = rewritten_text.split("\n")

    for para in original_doc.paragraphs:
        text = para.text.strip()

        if text:
            rewritten_line = rewritten_lines.pop(0).strip() if rewritten_lines else text
            new_para = new_doc.add_paragraph(rewritten_line)
            new_para.style = para.style  # Same styling as original (bold, italic etc.)
        else:
            new_doc.add_paragraph("")  # Preserve empty lines

    buffer = io.BytesIO()
    new_doc.save(buffer)
    buffer.seek(0)
    return buffer

# Streamlit App Layout
st.title("🚀 Resume Customizer - Keep Format, Rewrite for Job")

uploaded_file = st.file_uploader("Upload Your Resume (PDF/DOCX)", type=["pdf", "docx"])
company_requirement = st.text_area("Paste Company Job Description / Requirement")

if uploaded_file and company_requirement:
    if uploaded_file.name.endswith(".pdf"):
        resume_text = extract_text_from_pdf(uploaded_file)
        original_doc = None
    elif uploaded_file.name.endswith(".docx"):
        resume_text, original_doc = extract_text_from_word(uploaded_file)

    st.write("### Original Resume Preview (First 500 characters)")
    st.text(resume_text[:500])

    if st.button("Generate Company-Optimized Resume"):
        rewritten_resume = rewrite_content_section(resume_text, company_requirement)

        st.write("### Sample Rewritten Preview (First 500 chars)")
        st.text_area("Rewritten Text (Preview)", rewritten_resume[:500], height=150)

        if original_doc:
            tailored_resume = create_modified_resume(original_doc, rewritten_resume)
        else:
            # For PDF, create simple DOCX without format
            doc = Document()
            for line in rewritten_resume.split("\n"):
                doc.add_paragraph(line)
            tailored_resume = io.BytesIO()
            doc.save(tailored_resume)
            tailored_resume.seek(0)

        st.download_button(
            "📥 Download Optimized Resume (DOCX)",
            data=tailored_resume,
            file_name="Optimized_Resume.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )
