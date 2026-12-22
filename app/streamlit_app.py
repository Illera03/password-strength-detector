import streamlit as st
import joblib
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.utils import assess_password


# --- Set page configuration ---
st.set_page_config(page_title="Password Strength Detector", page_icon=":material/lock:", layout="centered")

# --- Load the pre-trained model and vectorizer ---
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Cached: Streamlit re-runs this script on every interaction
@st.cache_resource(show_spinner="Loading…")
def load_models():
    return [joblib.load(os.path.join(base_dir, "models", name))
            for name in ("password_model.pkl", "vectorizer.pkl", "scaler.pkl")]

model, vectorizer, scaler = load_models()

# level: (headline, explanation, color, filled segments of the meter)
LEVELS = {
    "weak": ("Weak", "Don't use this password.", "#ff7b7b", 1),
    "fair": ("Could be better", "Harder to guess, but not safe enough.", "#ffb84d", 2),
    "strong": ("Strong", "No common patterns found.", "#4fd18b", 3),
}


# --- Interface design ---
st.markdown("""
<style>
    .block-container { max-width: 40rem; padding-top: 12vh; }
    h1 { letter-spacing: -0.03em; }
    .stTextInput input { padding: 0.9rem 1rem; }
    .stTextInput [data-baseweb="input"], .stTextInput [data-baseweb="base-input"] { height: auto; }
    .meter { display: flex; gap: 6px; margin-bottom: 1.25rem; }
    .meter span { flex: 1; height: 6px; border-radius: 3px; background: #2a303a; }
    .verdict { font-size: 1.75rem; font-weight: 650; letter-spacing: -0.02em; line-height: 1.2; }
    .muted { color: #9aa3b2; }
    .facts { display: flex; flex-wrap: wrap; gap: 1rem 3rem; margin: 1.25rem 0 0.5rem; }
    .facts strong { display: block; font-size: 1.1rem; font-weight: 600; }
</style>
""", unsafe_allow_html=True)

st.title("Password Strength Detector", anchor=False)
st.markdown('<p class="muted">Some passwords look strong but are easy to guess. Check yours against patterns '
            'learned from millions of leaked passwords.</p>', unsafe_allow_html=True)

password = st.text_input("Password to check", type="password", autocomplete="off",
                         placeholder="Type a password and press Enter")


# --- Prediction ---
if password:
    level, crack_time, tips = assess_password(password, model, vectorizer, scaler)
    headline, explanation, color, filled = LEVELS[level]
    segments = f'<span style="background:{color}"></span>' * filled + "<span></span>" * (3 - filled)

    with st.container(border=True):
        st.markdown(f"""
<div role="status">
<div class="meter" aria-hidden="true">{segments}</div>
<div class="verdict" style="color:{color}">{headline}</div>
<div class="muted">{explanation}</div>
<div class="facts">
<div><span class="muted">Estimated time to crack</span><strong>{crack_time.capitalize()}</strong></div>
<div><span class="muted">Length</span><strong>{len(password)} characters</strong></div>
</div>
</div>
""", unsafe_allow_html=True)
        st.caption("At 10,000 guesses per second. Common patterns can fall much sooner.")

    if tips:
        st.markdown("**How to improve it**\n" + "".join(f"\n- {tip}" for tip in tips))


# --- Footer ---
st.caption("Passwords are checked on the server and never stored. Even so, avoid typing one you really use.  \n"
           "Educational project created by Jorge Illera Rivera")
