import streamlit as st
import re
from collections import Counter

st.set_page_config(
    page_title="Autocorrect Tool | Pinnacle Labs",
    page_icon="✏️",
    layout="wide",
)

st.markdown("""
<style>
    .stApp { background-color: #f0faf0; }
    .title-box {
        background: linear-gradient(135deg, #e65100, #ffa726);
        color: white; padding: 2rem; border-radius: 16px;
        text-align: center; margin-bottom: 2rem;
    }
    .card {
        background: white; border-radius: 12px; padding: 1.5rem;
        box-shadow: 0 2px 12px rgba(200,80,0,0.08);
        margin-bottom: 1rem; border-left: 5px solid #ffa726;
    }
    .corrected {
        background: #fff3e0; border-radius: 10px; padding: 1.2rem;
        font-size: 1.05rem; border-left: 5px solid #e65100;
        line-height: 1.8;
    }
    .error-word { color: #c62828; text-decoration: line-through; font-weight: 600; }
    .fixed-word { color: #2e7d32; font-weight: 700; background: #e8f5e9;
                  padding: 0 4px; border-radius: 4px; }
    .stat-box {
        background: linear-gradient(135deg, #fff3e0, #ffe0b2);
        border-radius: 10px; padding: 1rem; text-align: center;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="title-box">
    <h1>✏️ AI Autocorrect Tool</h1>
    <p>Smart spelling correction with context-aware suggestions</p>
    <small>Pinnacle Labs – AI Internship 2026</small>
</div>
""", unsafe_allow_html=True)

# ── Core spell-checking logic ─────────────────────────────────────────────────

# Frequency-weighted common English words
COMMON_WORDS = """
the be to of and a in that have it for not on with he as you do at
this but his by from they we say her she or an will my one all would
there their what so up out if about who get which go me when make can
like time no just him know take people into year your good some could them
see other than then now look only come its over think also back after use
two how our work first well way even new want because any these give day
most us new about after again against all almost also always among another
any are around ask back because been before being below between both brought
but call can come could day did different down each even every find first
follow found from get give go good great had has have help here high him
his home how important in into its just know large last later learn let
like little long look made make many may me mean men might more most move
much my name need never new next no not now number of off often old on
one only or other our out own part people place point put read right said
same say see seem set she show small so some something state still such
take than that the their them then there these they thing think those
through time to together too try under until up us use very was way we
well went were what when where which while who will with word work world
would write year you young
hello world python programming computer science technology machine learning
artificial intelligence data science software engineer developer
beautiful wonderful amazing fantastic incredible excellent perfect
receive believe achieve foreign friend piece eight height weight
necessary committee occurrence accommodate separate definitely
beginning immediately environment government experience government
python machine learning artificial intelligence neural network
algorithm programming language database software development
""".split()

# Build a word frequency model
WORD_FREQ = Counter(COMMON_WORDS)

# Additional domain words (always correct)
DOMAIN_WORDS = {
    "streamlit","python","github","linkedin","numpy","pandas","sklearn",
    "tensorflow","pytorch","keras","matplotlib","seaborn","plotly",
    "javascript","typescript","html","css","react","nodejs","django","flask",
    "postgresql","mongodb","mysql","sqlite","docker","kubernetes","aws","gcp",
    "azure","git","api","json","xml","csv","pdf","url","http","https",
    "ai","ml","nlp","cv","llm","gpt","bert","cnn","rnn","lstm","gan",
    "internship","pinnacle","autocorrect","spellcheck","grammar",
}

def get_all_words():
    return set(WORD_FREQ.keys()) | DOMAIN_WORDS

ALL_WORDS = get_all_words()

def edits1(word):
    """All strings at edit distance 1."""
    letters = 'abcdefghijklmnopqrstuvwxyz'
    splits = [(word[:i], word[i:]) for i in range(len(word) + 1)]
    deletes = [L + R[1:] for L, R in splits if R]
    transposes = [L + R[1] + R[0] + R[2:] for L, R in splits if len(R) > 1]
    replaces = [L + c + R[1:] for L, R in splits if R for c in letters]
    inserts = [L + c + R for L, R in splits for c in letters]
    return set(deletes + transposes + replaces + inserts)

def edits2(word):
    """All strings at edit distance 2."""
    return {e2 for e1 in edits1(word) for e2 in edits1(e1)}

def known(words):
    return {w for w in words if w in ALL_WORDS}

def candidates(word):
    return (known([word]) or known(edits1(word)) or known(edits2(word)) or [word])

def best_correction(word):
    cands = candidates(word)
    return max(cands, key=lambda w: WORD_FREQ.get(w, 0) + (1 if w in DOMAIN_WORDS else 0))

def is_correct(word):
    return word.lower() in ALL_WORDS or word.lower() in DOMAIN_WORDS

def correct_word(word):
    """Correct a single word, preserving case."""
    # Strip punctuation
    prefix = re.match(r'^[^a-zA-Z]*', word).group()
    suffix = re.search(r'[^a-zA-Z]*$', word).group()
    core = word[len(prefix):len(word)-len(suffix)] if suffix else word[len(prefix):]

    if not core:
        return word, False

    lower = core.lower()
    if is_correct(lower):
        return word, False

    corrected = best_correction(lower)
    if corrected == lower:
        return word, False

    # Preserve original case style
    if core.isupper():
        corrected = corrected.upper()
    elif core[0].isupper():
        corrected = corrected.capitalize()

    return prefix + corrected + suffix, True

def get_suggestions(word):
    """Return top-5 correction suggestions."""
    lower = re.sub(r'[^a-z]', '', word.lower())
    if not lower:
        return []
    cands = candidates(lower)
    scored = sorted(cands, key=lambda w: -WORD_FREQ.get(w, 0))
    return scored[:5]

def autocorrect_text(text):
    """Return corrected text + list of (original, corrected) pairs."""
    tokens = re.split(r'(\s+)', text)
    corrections = []
    corrected_tokens = []
    for token in tokens:
        if re.match(r'\s+', token):
            corrected_tokens.append(token)
            continue
        corrected, changed = correct_word(token)
        corrected_tokens.append(corrected)
        if changed:
            corrections.append((token, corrected))
    return "".join(corrected_tokens), corrections

def highlight_diff(original, corrected, corrections):
    """Return HTML showing changes inline."""
    orig_words = re.split(r'(\s+)', original)
    corr_words = re.split(r'(\s+)', corrected)
    result = []
    for ow, cw in zip(orig_words, corr_words):
        if re.match(r'\s+', ow):
            result.append(ow)
        elif ow != cw:
            result.append(
                f'<span class="error-word">{ow}</span> '
                f'<span class="fixed-word">{cw}</span>'
            )
        else:
            result.append(cw)
    return "".join(result)

# ── UI ────────────────────────────────────────────────────────────────────────

col1, col2 = st.columns([1, 1], gap="large")

SAMPLE = """I recieve your messege about the assignement.
Teh whether is beautifull todey.
She beleives that knowlege is verry importent.
The committie will accomodate the necesary changges.
Definately, this is an amazng opportunety for lerning."""

with col1:
    st.markdown("### 📝 Input Text")
    user_text = st.text_area("Type or paste text:", value=SAMPLE, height=220,
                              placeholder="Enter text with spelling mistakes...")

    mode = st.radio("Mode:", ["Auto-correct all", "Suggest only"], horizontal=True)
    check_btn = st.button("✏️ Check & Correct", type="primary", use_container_width=True)

with col2:
    st.markdown("### ✅ Corrected Output")
    output_area = st.empty()

if check_btn and user_text.strip():
    corrected, corrections = autocorrect_text(user_text)

    with col2:
        if corrections:
            html = highlight_diff(user_text, corrected, corrections)
            output_area.markdown(f'<div class="corrected">{html}</div>',
                                  unsafe_allow_html=True)
        else:
            output_area.markdown(
                '<div class="corrected" style="color:#2e7d32">✅ No spelling errors found!</div>',
                unsafe_allow_html=True)

    # Stats
    st.markdown("---")
    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown(f'<div class="stat-box"><h2>{len(user_text.split())}</h2><p>Words</p></div>',
                    unsafe_allow_html=True)
    with s2:
        st.markdown(f'<div class="stat-box"><h2>{len(corrections)}</h2><p>Corrections</p></div>',
                    unsafe_allow_html=True)
    with s3:
        acc = round((1 - len(corrections)/max(len(user_text.split()),1))*100, 1)
        st.markdown(f'<div class="stat-box"><h2>{acc}%</h2><p>Accuracy</p></div>',
                    unsafe_allow_html=True)

    # Corrections table
    if corrections:
        st.markdown("---")
        st.markdown("### 🔍 Correction Details")
        cols = st.columns([1, 1, 1])
        cols[0].markdown("**❌ Original**")
        cols[1].markdown("**✅ Corrected**")
        cols[2].markdown("**💡 Suggestions**")
        for orig, corr in corrections:
            c1, c2, c3 = st.columns([1, 1, 1])
            c1.markdown(f'<span style="color:#c62828">{orig}</span>', unsafe_allow_html=True)
            c2.markdown(f'<span style="color:#2e7d32;font-weight:700">{corr}</span>',
                        unsafe_allow_html=True)
            suggs = get_suggestions(orig)
            c3.markdown(", ".join(suggs[:4]))

        # Copy corrected text
        st.markdown("---")
        st.text_area("📋 Copy Corrected Text:", value=corrected, height=120)

# ── Word lookup ───────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("### 🔎 Check a Single Word")
wc1, wc2 = st.columns([2, 1])
with wc1:
    single_word = st.text_input("Enter a word:", placeholder="e.g. recieve")
with wc2:
    st.markdown("<br>", unsafe_allow_html=True)
    check_word_btn = st.button("Check Word")

if check_word_btn and single_word.strip():
    w = single_word.strip()
    if is_correct(w.lower()):
        st.success(f'✅ **"{w}"** is spelled correctly!')
    else:
        corr, _ = correct_word(w)
        suggs = get_suggestions(w)
        st.error(f'❌ **"{w}"** appears to be misspelled.')
        st.info(f'💡 Best correction: **{corr}**')
        st.markdown(f'Other suggestions: {", ".join(suggs)}')

st.markdown("---")
st.markdown("<center><small>Pinnacle Labs AI Internship 2026 · Autocorrect Tool · Peter Norvig's Algorithm</small></center>",
            unsafe_allow_html=True)
