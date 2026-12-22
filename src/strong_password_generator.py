import random
import string

ALPHANUMERIC = string.ascii_letters + string.digits
ALL_CHARS = ALPHANUMERIC + "!@#$%^&*()-_=+"

def generate_password(min_length=12, max_length=20, chars=ALL_CHARS):
    return "".join(random.choices(chars, k=random.randint(min_length, max_length)))


if __name__ == "__main__":
    with open("data/strong_passwords.txt", "w", encoding="utf-8") as f:
        for _ in range(9484088):
            f.write(generate_password() + "\n")
