import streamlit as st
import spacy
import fitz  # PyMuPDF for PDF
import docx
import pandas as pd
import plotly.express as px

# ---------------- OOP Classes ---------------- #

class Resume:
    def __init__(self, file):
        self.file = file
        self.text = self.extract_text()

    def extract_text(self):
        if self.file is None:
            return ""
        if self.file.name.endswith(".pdf"):
            return self.extract_pdf()
        elif self.file.name.endswith(".docx"):
            return self.extract_docx()
        else:
            return ""

    def extract_pdf(self):
        text = ""
        try:
            pdf = fitz.open(stream=self.file.read(), filetype="pdf")
            for page in pdf:
                text += page.get_text()
        except Exception:
            return ""
        return text

    def extract_docx(self):
        text = ""
        try:
            doc = docx.Document(self.file)
            for para in doc.paragraphs:
                text += para.text + "\n"
        except Exception:
            return ""
        return text

    def extract_skills(self, nlp):
        doc = nlp(self.text.lower())
        return set([token.text for token in doc if token.is_alpha])


class JobDescription:
    def __init__(self, jd_text):
        self.text = jd_text.lower()

    def extract_skills(self, nlp):
        doc = nlp(self.text)
        return set([token.text for token in doc if token.is_alpha])


class Analyzer:
    def __init__(self, resume_skills, jd_skills):
        self.resume_skills = resume_skills
        self.jd_skills = jd_skills

    def get_results(self):
        matched = self.resume_skills.intersection(self.jd_skills)
        missing = self.jd_skills.difference(self.resume_skills)
        extra = self.resume_skills.difference(self.jd_skills)

        score = round((len(matched) / len(self.jd_skills)) * 100, 2) if self.jd_skills else 0

        return matched, missing, extra, score


class Dashboard:
    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")

    def run(self):
        st.title("📊 Skill-Based Resume Analyzer")

        uploaded_file = st.file_uploader("Upload Resume (PDF/DOCX)", type=["pdf", "docx"])
        jd_text = st.text_area("Paste Job Description Here:")

        if uploaded_file and jd_text:
            resume = Resume(uploaded_file)
            jd = JobDescription(jd_text)

            resume_skills = resume.extract_skills(self.nlp)
            jd_skills = jd.extract_skills(self.nlp)

            analyzer = Analyzer(resume_skills, jd_skills)
            matched, missing, extra, score = analyzer.get_results()

            st.subheader("✅ Compatibility Score")
            st.metric("Match Percentage", f"{score}%")

            # Highlighting
            st.subheader("📝 Skill Highlights")
            st.markdown(
                f"<span style='color:green'>Matched Skills: {', '.join(matched) if matched else 'None'}</span><br>"
                f"<span style='color:red'>Missing Skills: {', '.join(missing) if missing else 'None'}</span><br>"
                f"<span style='color:blue'>Extra Skills: {', '.join(extra) if extra else 'None'}</span>",
                unsafe_allow_html=True
            )

            # Table
            df = pd.DataFrame({
                "Matched Skills": [", ".join(matched)],
                "Missing Skills": [", ".join(missing)],
                "Extra Skills": [", ".join(extra)]
            })
            st.subheader("📋 Summary Table")
            st.dataframe(df)

            # Pie Chart
            st.subheader("📊 Skill Match Distribution")
            chart_data = pd.DataFrame({
                "Category": ["Matched", "Missing", "Extra"],
                "Count": [len(matched), len(missing), len(extra)]
            })
            fig = px.pie(chart_data, names="Category", values="Count", color="Category",
                         color_discrete_map={"Matched": "green", "Missing": "red", "Extra": "blue"})
            st.plotly_chart(fig)

if __name__ == "__main__":
    app = Dashboard()
    app.run()
