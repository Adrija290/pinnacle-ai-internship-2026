import streamlit as st
import urllib.request
import urllib.parse
import json
import time

st.set_page_config(
    page_title="Translator App | Pinnacle Labs",
    page_icon="🌐",
    layout="wide",
)

st.markdown("""
<style>
    .stApp { background-color: #f0faf0; }
    .title-box {
        background: linear-gradient(135deg, #1565c0, #42a5f5);
        color: white; padding: 2rem; border-radius: 16px;
        text-align: center; margin-bottom: 2rem;
    }
    .card {
        background: white; border-radius: 12px; padding: 1.5rem;
        box-shadow: 0 2px 12px rgba(0,0,100,0.08);
        margin-bottom: 1rem;
    }
    .result-box {
        background: #e3f2fd; border-radius: 10px; padding: 1.2rem;
        font-size: 1.1rem; border-left: 5px solid #1976d2;
        min-height: 80px;
    }
    .lang-badge {
        display: inline-block; background: #1565c0; color: white;
        padding: 4px 14px; border-radius: 20px; font-size: 0.85rem;
        margin: 3px;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="title-box">
    <h1>🌐 AI Translator App</h1>
    <p>Real-time translation across 30+ languages</p>
    <small>Pinnacle Labs – AI Internship 2026</small>
</div>
""", unsafe_allow_html=True)

# ── Language map ──────────────────────────────────────────────────────────────
LANGUAGES = {
    "Auto Detect": "auto",
    "English": "en", "Hindi": "hi", "Bengali": "bn", "Tamil": "ta",
    "Telugu": "te", "Marathi": "mr", "Gujarati": "gu", "Kannada": "kn",
    "Malayalam": "ml", "Punjabi": "pa", "Urdu": "ur", "Odia": "or",
    "Spanish": "es", "French": "fr", "German": "de", "Italian": "it",
    "Portuguese": "pt", "Russian": "ru", "Japanese": "ja", "Chinese (Simplified)": "zh-CN",
    "Chinese (Traditional)": "zh-TW", "Korean": "ko", "Arabic": "ar", "Turkish": "tr",
    "Dutch": "nl", "Polish": "pl", "Swedish": "sv", "Norwegian": "no",
    "Danish": "da", "Greek": "el", "Hebrew": "he", "Thai": "th",
    "Vietnamese": "vi", "Indonesian": "id", "Malay": "ms", "Swahili": "sw",
}

def translate_text(text, src_lang, tgt_lang):
    """Use MyMemory free API (no key needed, 5000 chars/day free)."""
    if not text.strip():
        return ""
    if src_lang == "auto":
        lang_pair = f"en|{tgt_lang}"
    else:
        lang_pair = f"{src_lang}|{tgt_lang}"
    params = urllib.parse.urlencode({"q": text, "langpair": lang_pair})
    url = f"https://api.mymemory.translated.net/get?{params}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode())
        if data.get("responseStatus") == 200:
            return data["responseData"]["translatedText"]
        return f"[API Error: {data.get('responseDetails','Unknown')}]"
    except Exception as e:
        return f"[Connection Error: {e}]"


# ── Main UI ───────────────────────────────────────────────────────────────────
col1, col2 = st.columns(2, gap="large")

with col1:
    st.markdown("#### 📝 Source Language")
    src_lang_name = st.selectbox("From", list(LANGUAGES.keys()), index=0, key="src")
    source_text = st.text_area("Enter text to translate:", height=200,
                                placeholder="Type or paste text here...")

with col2:
    st.markdown("#### 🎯 Target Language")
    tgt_options = [k for k in LANGUAGES.keys() if k != "Auto Detect"]
    tgt_default = tgt_options.index("Hindi") if "Hindi" in tgt_options else 0
    tgt_lang_name = st.selectbox("To", tgt_options, index=tgt_default, key="tgt")
    st.markdown("**Translation:**")
    result_placeholder = st.empty()

# ── Translate button ──────────────────────────────────────────────────────────
st.markdown("")
bcol1, bcol2, bcol3 = st.columns([1, 1, 1])
with bcol2:
    translate_btn = st.button("🌐 Translate", use_container_width=True, type="primary")

if translate_btn:
    if not source_text.strip():
        st.warning("Please enter some text to translate.")
    else:
        src_code = LANGUAGES[src_lang_name]
        tgt_code = LANGUAGES[tgt_lang_name]
        if src_code == tgt_code:
            st.info("Source and target languages are the same!")
        else:
            with st.spinner("Translating..."):
                result = translate_text(source_text, src_code, tgt_code)
            result_placeholder.markdown(f'<div class="result-box">{result}</div>',
                                        unsafe_allow_html=True)
            st.success("✅ Translation complete!")

            # Copy-friendly text area
            st.text_area("📋 Copy Translation:", value=result, height=100)

# ── Quick phrase examples ─────────────────────────────────────────────────────
st.markdown("---")
st.markdown("### 💬 Quick Translate Examples")

phrases = [
    ("Hello, how are you?", "Hello, how are you?"),
    ("Thank you very much!", "Thank you very much!"),
    ("Where is the nearest hospital?", "Where is the nearest hospital?"),
    ("I love learning new languages.", "I love learning new languages."),
]

cols = st.columns(4)
for i, (label, phrase) in enumerate(phrases):
    with cols[i]:
        if st.button(f'"{label[:20]}..."', key=f"quick_{i}"):
            tgt_code = LANGUAGES[tgt_lang_name]
            with st.spinner("Translating..."):
                result = translate_text(phrase, "en", tgt_code)
            st.markdown(f"**Original:** {phrase}")
            st.success(f"**Translated:** {result}")

# ── Language showcase ─────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("### 🌍 Supported Languages")
badges = "".join(f'<span class="lang-badge">{lang}</span>'
                 for lang in list(LANGUAGES.keys())[1:])
st.markdown(f'<div class="card">{badges}</div>', unsafe_allow_html=True)

st.markdown("---")
st.markdown("<center><small>Pinnacle Labs AI Internship 2026 · Translator App · Powered by MyMemory API</small></center>",
            unsafe_allow_html=True)
