import streamlit as st
import json
import re
from collections import defaultdict, Counter
import math

st.set_page_config(
    page_title="Teachable Machine | Pinnacle Labs",
    page_icon="🤖",
    layout="wide",
)

st.markdown("""
<style>
    .stApp { background-color: #f0faf0; }
    .title-box {
        background: linear-gradient(135deg, #6a1b9a, #ce93d8);
        color: white; padding: 2rem; border-radius: 16px;
        text-align: center; margin-bottom: 2rem;
    }
    .card {
        background: white; border-radius: 12px; padding: 1.5rem;
        box-shadow: 0 2px 12px rgba(100,0,100,0.08);
        margin-bottom: 1rem; border-left: 5px solid #ab47bc;
    }
    .label-badge {
        display: inline-block; padding: 5px 14px; border-radius: 20px;
        color: white; margin: 4px; font-size: 0.9rem; font-weight: 600;
    }
    .predict-box {
        background: linear-gradient(135deg, #f3e5f5, #e1bee7);
        border-radius: 12px; padding: 1.5rem; text-align: center;
        font-size: 1.3rem; font-weight: 700; color: #4a148c;
        border: 2px solid #ab47bc;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="title-box">
    <h1>🤖 Teachable Machine</h1>
    <p>Train an AI classifier with your own examples – no code needed!</p>
    <small>Pinnacle Labs – AI Internship 2026</small>
</div>
""", unsafe_allow_html=True)

# ── Naive Bayes text classifier ───────────────────────────────────────────────

COLORS = ["#e53935","#1e88e5","#43a047","#fb8c00","#8e24aa",
          "#00acc1","#6d4c41","#039be5","#c0ca33","#e91e63"]

def tokenize(text):
    return re.findall(r"\b[a-z]{2,}\b", text.lower())

def train_naive_bayes(training_data):
    """training_data: {label: [text, ...]}"""
    word_counts = defaultdict(Counter)
    label_counts = Counter()
    vocab = set()
    for label, texts in training_data.items():
        for text in texts:
            tokens = tokenize(text)
            word_counts[label].update(tokens)
            vocab.update(tokens)
            label_counts[label] += 1
    return word_counts, label_counts, vocab

def predict_naive_bayes(text, word_counts, label_counts, vocab):
    tokens = tokenize(text)
    if not tokens:
        return {}, None
    total_docs = sum(label_counts.values())
    scores = {}
    for label in label_counts:
        log_prob = math.log(label_counts[label] / total_docs)
        total_words = sum(word_counts[label].values()) + len(vocab)
        for token in tokens:
            count = word_counts[label].get(token, 0) + 1  # Laplace smoothing
            log_prob += math.log(count / total_words)
        scores[label] = log_prob
    # Softmax-like normalization to probabilities
    max_score = max(scores.values())
    exp_scores = {k: math.exp(v - max_score) for k, v in scores.items()}
    total = sum(exp_scores.values())
    probs = {k: round(v / total * 100, 1) for k, v in exp_scores.items()}
    best = max(probs, key=probs.get)
    return probs, best

# ── Session state ─────────────────────────────────────────────────────────────

if "training_data" not in st.session_state:
    st.session_state.training_data = {}
if "model_trained" not in st.session_state:
    st.session_state.model_trained = False
if "model" not in st.session_state:
    st.session_state.model = None

# ── Sidebar: add labels ───────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("### 🏷️ Manage Labels")
    new_label = st.text_input("Add a new class label:", placeholder="e.g. Sports")
    if st.button("➕ Add Label") and new_label.strip():
        label = new_label.strip().title()
        if label not in st.session_state.training_data:
            st.session_state.training_data[label] = []
            st.session_state.model_trained = False
            st.success(f"Label '{label}' added!")
        else:
            st.warning("Label already exists.")

    if st.session_state.training_data:
        st.markdown("---")
        st.markdown("### 📊 Training Summary")
        for i, (label, texts) in enumerate(st.session_state.training_data.items()):
            color = COLORS[i % len(COLORS)]
            st.markdown(f'<span class="label-badge" style="background:{color}">{label}</span> '
                        f'— **{len(texts)}** examples', unsafe_allow_html=True)

    st.markdown("---")
    if st.button("🗑️ Reset Everything"):
        st.session_state.training_data = {}
        st.session_state.model_trained = False
        st.session_state.model = None
        st.rerun()

# ── Load default demo data ────────────────────────────────────────────────────

if not st.session_state.training_data:
    st.session_state.training_data = {
        "Sports": [
            "The football team won the championship last night",
            "Cricket match ended in a thrilling draw",
            "The player scored a hat-trick in the game",
            "Basketball season starts next month",
            "Tennis grand slam tournament begins",
            "Swimming world record broken yesterday",
        ],
        "Technology": [
            "The new AI model outperforms all previous versions",
            "Python is the most popular programming language",
            "Machine learning is transforming industries",
            "The smartphone has a powerful processor",
            "Software engineers are in high demand",
            "Deep learning neural networks learn patterns",
        ],
        "Food": [
            "The restaurant serves delicious biryani and curry",
            "Baking bread at home is very satisfying",
            "The chef prepared an amazing pasta dish",
            "Eating healthy vegetables and fruits daily",
            "The dessert was made with chocolate and cream",
            "Street food tastes better than fine dining",
        ],
    }
    st.info("💡 Demo data loaded! Add your own examples or start predicting.")

# ── Main: Training section ────────────────────────────────────────────────────

tab1, tab2 = st.tabs(["🏋️ Train the Model", "🔮 Predict"])

with tab1:
    if not st.session_state.training_data:
        st.warning("Add at least 2 labels from the sidebar to begin training.")
    else:
        st.markdown("### ➕ Add Training Examples")
        label_options = list(st.session_state.training_data.keys())
        selected_label = st.selectbox("Select label:", label_options)
        example_text = st.text_area("Training example:", height=80,
                                    placeholder="Type an example sentence for this label...")

        if st.button("➕ Add Example"):
            if example_text.strip():
                st.session_state.training_data[selected_label].append(example_text.strip())
                st.session_state.model_trained = False
                st.success(f"Added to '{selected_label}'!")
            else:
                st.warning("Please enter some text.")

        # Show training examples per label
        st.markdown("---")
        st.markdown("### 📚 Current Training Data")
        for i, (label, texts) in enumerate(st.session_state.training_data.items()):
            color = COLORS[i % len(COLORS)]
            with st.expander(f"🏷️ {label} — {len(texts)} examples"):
                for j, t in enumerate(texts):
                    c1, c2 = st.columns([10, 1])
                    with c1:
                        st.markdown(f"• {t}")
                    with c2:
                        if st.button("🗑️", key=f"del_{label}_{j}"):
                            st.session_state.training_data[label].pop(j)
                            st.session_state.model_trained = False
                            st.rerun()

        st.markdown("---")
        min_examples = min(len(v) for v in st.session_state.training_data.values())
        enough = len(st.session_state.training_data) >= 2 and min_examples >= 2

        if enough:
            if st.button("🚀 Train Model", type="primary", use_container_width=True):
                with st.spinner("Training Naive Bayes classifier..."):
                    wc, lc, vocab = train_naive_bayes(st.session_state.training_data)
                    st.session_state.model = (wc, lc, vocab)
                    st.session_state.model_trained = True
                st.success(f"✅ Model trained on {sum(len(v) for v in st.session_state.training_data.values())} "
                           f"examples across {len(st.session_state.training_data)} labels!")
                st.balloons()
        else:
            st.warning("Need at least **2 labels** with **2+ examples each** to train.")

with tab2:
    if not st.session_state.model_trained:
        st.warning("⚠️ Please train the model first in the **Train** tab.")
    else:
        st.markdown("### 🔮 Classify New Text")
        predict_text = st.text_area("Enter text to classify:", height=120,
                                    placeholder="Type something here and see which category it belongs to...")

        if st.button("🔮 Predict", type="primary", use_container_width=True):
            if predict_text.strip():
                wc, lc, vocab = st.session_state.model
                probs, best = predict_naive_bayes(predict_text, wc, lc, vocab)
                if best:
                    i = list(st.session_state.training_data.keys()).index(best)
                    color = COLORS[i % len(COLORS)]
                    st.markdown(f"""
                    <div class="predict-box">
                        🎯 Predicted: <span style="color:{color}">{best}</span>
                        &nbsp;({probs[best]}% confidence)
                    </div>
                    """, unsafe_allow_html=True)
                    st.markdown("#### 📊 Confidence Scores")
                    for label, pct in sorted(probs.items(), key=lambda x: -x[1]):
                        j = list(st.session_state.training_data.keys()).index(label)
                        c = COLORS[j % len(COLORS)]
                        st.markdown(f"**{label}**")
                        st.progress(int(pct), text=f"{pct}%")
                else:
                    st.error("Could not classify — try adding more training examples.")
            else:
                st.warning("Enter some text to classify.")

        st.markdown("---")
        st.markdown("### 🧪 Test with Sample Sentences")
        samples = [
            "The athlete broke the world record",
            "I love eating homemade pizza",
            "Neural networks are trained with gradient descent",
            "The team played brilliantly in the finals",
            "The spices in this dish are incredible",
        ]
        for s in samples:
            if st.button(f'➡️ "{s[:45]}..."', key=f"sample_{s[:15]}"):
                wc, lc, vocab = st.session_state.model
                probs, best = predict_naive_bayes(s, wc, lc, vocab)
                if best:
                    st.success(f'**"{s}"** → **{best}** ({probs[best]}%)')

st.markdown("---")
st.markdown("<center><small>Pinnacle Labs AI Internship 2026 · Teachable Machine · Naive Bayes Classifier</small></center>",
            unsafe_allow_html=True)
