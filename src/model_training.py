"""Trains the model that tells human-made passwords from random ones.

Both classes share the same length range, so the model has to learn patterns instead of length.
"""
import random
import string
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import classification_report
from utils import extract_features
from strong_password_generator import generate_password, ALPHANUMERIC, ALL_CHARS

SAMPLES = 100_000
# Random passwords without symbols matter: otherwise the model learns "has symbols = random"
CHARSETS = [ALL_CHARS] * 3 + [ALPHANUMERIC, string.ascii_lowercase + string.digits]
random.seed(42)


def char_types(pwd):
    """How many of these it has: uppercase, lowercase, digit, symbol."""
    return sum([any(c.isupper() for c in pwd), any(c.islower() for c in pwd),
                any(c.isdigit() for c in pwd), any(not c.isalnum() for c in pwd)])


def random_passwords(n):
    return [generate_password(8, 20, random.choice(CHARSETS)) for _ in range(n)]


# --- Load leaked passwords: even lines for training, odd lines for evaluation ---
print("📦 Loading leaked passwords...")
train, train_3_types, train_4_types, held_out = [], [], [], []
with open("data/rockyou.txt", encoding="utf-8", errors="ignore") as f:
    for i, line in enumerate(f):
        pwd = line.rstrip("\n")
        if not 8 <= len(pwd) <= 20:
            continue
        types = char_types(pwd)
        if i % 2:
            if types >= 3:
                held_out.append(pwd)
            continue
        if i % 30 == 0:  # enough for the sample below without loading the whole file
            train.append(pwd)
        if types >= 3:
            train_3_types.append(pwd)
        if types == 4:
            train_4_types.append(pwd)

# Complex leaked passwords are rare but are the ones that fool simple checkers, so they are oversampled
weak = (random.sample(train, SAMPLES) + random.sample(train_3_types, SAMPLES)
        + random.choices(train_4_types, k=SAMPLES))
passwords = weak + random_passwords(len(weak))
labels = [0] * len(weak) + [1] * len(weak)

print("🚀 Training...")
# Upper/lowercase mix is a strong hint of randomness, so keep it
vectorizer = TfidfVectorizer(analyzer="char", ngram_range=(1, 3), max_features=20000, lowercase=False)
vectorizer.fit(passwords[::4])
X, scaler = extract_features(passwords, vectorizer)
model = SGDClassifier(loss="log_loss", random_state=42).fit(X, labels)

print("📊 Evaluation on complex passwords not seen in training:")
test = random.sample(held_out, 20_000)
X_test, _ = extract_features(test + random_passwords(len(test)), vectorizer, scaler)
print(classification_report([0] * len(test) + [1] * len(test), model.predict(X_test),
                            target_names=["leaked", "random"]))

joblib.dump(model, "models/password_model.pkl")
joblib.dump(vectorizer, "models/vectorizer.pkl")
joblib.dump(scaler, "models/scaler.pkl")
print("💾 Model, vectorizer and scaler saved to /models")
