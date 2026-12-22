import math
import numpy as np
import scipy.sparse
from sklearn.preprocessing import StandardScaler
from zxcvbn import zxcvbn


def calc_entropy(pwd):
    charset = 0
    if any(c.islower() for c in pwd): charset += 26
    if any(c.isupper() for c in pwd): charset += 26
    if any(c.isdigit() for c in pwd): charset += 10
    if any(c in "!@#$%^&*()-_+=[]{};:'\",.<>/?\\|" for c in pwd): charset += 32
    if charset == 0: return 0
    return round(len(pwd) * math.log2(charset), 2)

def extract_features(passwords, vectorizer, scaler=None, fit_scaler=False):
    tfidf = vectorizer.transform(passwords)
    
    # Extra features
    lengths = [[len(p)] for p in passwords]
    entropies = [[calc_entropy(p)] for p in passwords]
    extra = np.array([length + entropy for length, entropy in zip(lengths, entropies)])
    
    # Escalado
    if scaler is None:
        scaler = StandardScaler()
        fit_scaler = True
        
    if fit_scaler:
        extra_scaled = scaler.fit_transform(extra)
    else:
        extra_scaled = scaler.transform(extra)
        
    X_final = scipy.sparse.hstack([tfidf, extra_scaled])
    return X_final, scaler


def assess_password(pwd, model, vectorizer, scaler):
    """Returns (level, crack_time, tips); level is "weak", "fair" or "strong"."""
    # zxcvbn rejects more than 72 characters
    result = zxcvbn(pwd[:72])
    guesses = float(result["guesses_log10"])  # 8 = 100 million guesses
    X, _ = extract_features([pwd], vectorizer, scaler)
    # Very long passwords are safe even when they look human (e.g. passphrases)
    looks_human = model.predict(X)[0] == 0 and guesses < 16

    if guesses < 8 or (looks_human and guesses < 10):
        level = "weak"
    elif looks_human or guesses < 10:
        level = "fair"
    else:
        level = "strong"

    tips = []
    if level != "strong":
        feedback = result["feedback"]
        if feedback["warning"]:
            tips.append(feedback["warning"])
        if looks_human:
            tips.append("It looks like passwords people make up (words, names, dates), and attackers try those first.")
        tips += feedback["suggestions"]
        if len(pwd) < 12:
            tips.append("Use at least 12 characters.")
        tips.append("Best option: let a password manager generate a random one.")
    return level, result["crack_times_display"]["offline_slow_hashing_1e4_per_second"], tips
