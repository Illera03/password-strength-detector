"""Run with: python tests/test_assess_password.py"""
import os
import sys
import joblib
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(base_dir)
from src.utils import assess_password

models = [joblib.load(os.path.join(base_dir, "models", name))
          for name in ("password_model.pkl", "vectorizer.pkl", "scaler.pkl")]

EXPECTED = {
    "weak": ["password", "H0l@123:)", "P@ssw0rd2024!", "Iloveyou2024!!", "a" * 100, " ", "ñ"],
    "fair": ["RealMadrid2024!", "Contraseña2024!", "Verano2025!!", "x7#Kq2!v"],
    "strong": ["W!qRz9@v$M2e", "r^9nJZu8XBr8Mjs", "glacier-mango-tuba-ferret"],
}
for level, passwords in EXPECTED.items():
    for pwd in passwords:
        got, _, tips = assess_password(pwd, *models)
        assert got == level, f"{pwd!r}: expected {level}, got {got}"
        assert bool(tips) == (level != "strong"), pwd
print("OK")
