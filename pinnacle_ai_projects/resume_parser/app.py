import streamlit as st
import re
import json
import io

# ── Optional heavy deps ──────────────────────────────────────────────────────
try:
    import pdfplumber
    PDF_OK = True
except ImportError:
    PDF_OK = False

try:
    import docx
    DOCX_OK = True
except ImportError:
    DOCX_OK = False

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Resume Parser | Pinnacle Labs",
    page_icon="📄",
    layout="wide",
)

# ── Styles ───────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    body { background-color: #f0faf0; }
    .main { background-color: #f0faf0; }
    .stApp { background-color: #f0faf0; }
    .title-box {
        background: linear-gradient(135deg, #2e7d32, #66bb6a);
        color: white; padding: 2rem; border-radius: 16px;
        text-align: center; margin-bottom: 2rem;
    }
    .card {
        background: white; border-radius: 12px; padding: 1.5rem;
        box-shadow: 0 2px 12px rgba(0,100,0,0.08);
        margin-bottom: 1rem; border-left: 5px solid #66bb6a;
    }
    .tag {
        display: inline-block; background: #e8f5e9; color: #2e7d32;
        padding: 4px 12px; border-radius: 20px; margin: 3px;
        font-size: 0.85rem; font-weight: 500;
    }
    .section-head { color: #2e7d32; font-weight: 700; font-size: 1.1rem; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="title-box">
    <h1>📄 AI Resume Parser</h1>
    <p>Extract and organize key information from resumes instantly</p>
    <small>Pinnacle Labs – AI Internship 2026</small>
</div>
""", unsafe_allow_html=True)

# ── Extraction helpers ────────────────────────────────────────────────────────

def extract_text_from_file(uploaded_file):
    name = uploaded_file.name.lower()
    if name.endswith(".pdf"):
        if not PDF_OK:
            st.error("pdfplumber not installed. Run: pip install pdfplumber")
            return ""
        with pdfplumber.open(io.BytesIO(uploaded_file.read())) as pdf:
            return "\n".join(p.extract_text() or "" for p in pdf.pages)
    elif name.endswith(".docx"):
        if not DOCX_OK:
            st.error("python-docx not installed. Run: pip install python-docx")
            return ""
        doc = docx.Document(io.BytesIO(uploaded_file.read()))
        return "\n".join(p.text for p in doc.paragraphs)
    else:
        return uploaded_file.read().decode("utf-8", errors="ignore")


def extract_emails(text):
    return list(set(re.findall(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", text)))


def extract_phones(text):
    raw = re.findall(r"[\+]?[\d\s\-\(\)]{10,15}", text)
    cleaned = [re.sub(r"[\s\-\(\)]", "", p) for p in raw]
    return list(set(c for c in cleaned if 10 <= len(c) <= 15))


def extract_linkedin(text):
    m = re.findall(r"linkedin\.com/in/[\w\-]+", text, re.IGNORECASE)
    return list(set(m))


def extract_github(text):
    m = re.findall(r"github\.com/[\w\-]+", text, re.IGNORECASE)
    return list(set(m))


def extract_name(text):
    lines = [l.strip() for l in text.strip().splitlines() if l.strip()]
    for line in lines[:5]:
        words = line.split()
        if 2 <= len(words) <= 4 and all(w[0].isupper() for w in words if w.isalpha()):
            return line
    return lines[0] if lines else "Not Found"


def extract_skills(text):
    skill_keywords = [
        "Python","Java","JavaScript","TypeScript","C++","C#","Go","Rust","Swift","Kotlin",
        "HTML","CSS","React","Angular","Vue","Node.js","Django","Flask","FastAPI","Spring",
        "SQL","MySQL","PostgreSQL","MongoDB","Redis","SQLite","Firebase","Supabase",
        "Machine Learning","Deep Learning","NLP","Computer Vision","TensorFlow","PyTorch",
        "Keras","scikit-learn","Pandas","NumPy","Matplotlib","Seaborn","OpenCV",
        "Docker","Kubernetes","AWS","Azure","GCP","Git","GitHub","Linux","Bash",
        "Streamlit","REST API","GraphQL","Microservices","Agile","Scrum",
        "Excel","Power BI","Tableau","Data Analysis","Data Science","AI","ML",
    ]
    found = [s for s in skill_keywords if re.search(rf"\b{re.escape(s)}\b", text, re.IGNORECASE)]
    return list(set(found))


def extract_education(text):
    edu_kw = ["B.Tech","B.E","B.Sc","M.Tech","M.Sc","MBA","PhD","Bachelor","Master",
               "Diploma","12th","10th","SSLC","HSC","SSC","University","College","Institute"]
    lines = text.splitlines()
    edu = []
    for i, line in enumerate(lines):
        if any(k.lower() in line.lower() for k in edu_kw):
            edu.append(line.strip())
            if i + 1 < len(lines) and lines[i+1].strip():
                edu.append("  " + lines[i+1].strip())
    return edu[:8]


def extract_experience(text):
    exp_kw = ["intern","engineer","developer","analyst","manager","lead","associate",
               "trainee","consultant","specialist","coordinator","architect"]
    lines = text.splitlines()
    exp = []
    for i, line in enumerate(lines):
        if any(k.lower() in line.lower() for k in exp_kw):
            exp.append(line.strip())
    return list(dict.fromkeys(exp))[:8]


def extract_section(text, headers):
    """Extract raw text under a section heading."""
    pattern = "|".join(re.escape(h) for h in headers)
    match = re.search(rf"({pattern})[:\s]*\n(.*?)(\n[A-Z]{{3,}}|\Z)", text,
                      re.IGNORECASE | re.DOTALL)
    if match:
        return match.group(2).strip()
    return ""


def parse_resume(text):
    return {
        "name": extract_name(text),
        "emails": extract_emails(text),
        "phones": extract_phones(text),
        "linkedin": extract_linkedin(text),
        "github": extract_github(text),
        "skills": extract_skills(text),
        "education": extract_education(text),
        "experience": extract_experience(text),
    }

# ── UI ────────────────────────────────────────────────────────────────────────

col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown("### 📤 Upload Resume")
    uploaded = st.file_uploader("Supports PDF, DOCX, TXT", type=["pdf","docx","txt"])

    st.markdown("---")
    st.markdown("### ✏️ Or Paste Resume Text")
    sample = """John Doe
john.doe@email.com | +91-9876543210
linkedin.com/in/johndoe | github.com/johndoe

Education:
B.Tech in Computer Science – XYZ University (2021–2025)

Skills: Python, Machine Learning, TensorFlow, Flask, SQL, Docker, React

Experience:
Software Engineering Intern – ABC Corp (Jun 2024 – Aug 2024)
Developed REST APIs using Flask and deployed on AWS.

ML Intern – DataTech Solutions (Jan 2024 – May 2024)
Built a sentiment analysis model using BERT achieving 92% accuracy.
"""
    text_input = st.text_area("Paste resume text here:", value=sample, height=280)

with col2:
    raw_text = ""
    if uploaded:
        raw_text = extract_text_from_file(uploaded)
        st.success(f"✅ File uploaded: {uploaded.name}")
    elif text_input.strip():
        raw_text = text_input

    if raw_text.strip():
        data = parse_resume(raw_text)

        st.markdown("### 🧾 Parsed Resume Information")

        # Contact info card
        st.markdown(f"""
        <div class="card">
            <div class="section-head">👤 Personal Details</div><br>
            <b>Name:</b> {data['name']}<br>
            <b>Email:</b> {', '.join(data['emails']) if data['emails'] else '—'}<br>
            <b>Phone:</b> {', '.join(data['phones']) if data['phones'] else '—'}<br>
            <b>LinkedIn:</b> {', '.join(data['linkedin']) if data['linkedin'] else '—'}<br>
            <b>GitHub:</b> {', '.join(data['github']) if data['github'] else '—'}
        </div>
        """, unsafe_allow_html=True)

        # Skills card
        if data["skills"]:
            tags = "".join(f'<span class="tag">{s}</span>' for s in sorted(data["skills"]))
            st.markdown(f"""
            <div class="card">
                <div class="section-head">🛠️ Skills Detected ({len(data['skills'])})</div><br>
                {tags}
            </div>
            """, unsafe_allow_html=True)

        # Education
        if data["education"]:
            edu_text = "<br>".join(data["education"])
            st.markdown(f"""
            <div class="card">
                <div class="section-head">🎓 Education</div><br>
                {edu_text}
            </div>
            """, unsafe_allow_html=True)

        # Experience
        if data["experience"]:
            exp_text = "<br>".join(f"• {e}" for e in data["experience"])
            st.markdown(f"""
            <div class="card">
                <div class="section-head">💼 Experience</div><br>
                {exp_text}
            </div>
            """, unsafe_allow_html=True)

        # Download JSON
        st.markdown("---")
        json_str = json.dumps(data, indent=2)
        st.download_button(
            label="⬇️ Download Parsed Data (JSON)",
            data=json_str,
            file_name="parsed_resume.json",
            mime="application/json",
        )
    else:
        st.info("Upload a resume or paste text on the left to begin parsing.")

st.markdown("---")
st.markdown("<center><small>Pinnacle Labs AI Internship 2026 · Resume Parser</small></center>",
            unsafe_allow_html=True)
