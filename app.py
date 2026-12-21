import hashlib
import hmac
import os
import random
import re
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

PARTICIPANTS = [
    "محمد",
    "جمانه",
    "سيرين",
    "تويا",
    "نسرين",
    "منال",
    "منى",
    "مها",
    "الحجه",
    "علي",
    "لوجي",
    "ادهم",
    "ريناد",
]

# Set SECRET_SEED in Render's Environment Variables to lock in both the
# pairings and every person's secret 4-digit code across restarts/deploys.
SECRET_SEED = os.environ.get("SECRET_SEED", "family-secret-santa-2026")

# Set ADMIN_KEY in Render's Environment Variables to protect /organizer
# where you grab each person's secret code to send on WhatsApp.
ADMIN_KEY = os.environ.get("ADMIN_KEY", "santa-organizer-2026")


def normalize_arabic(text: str) -> str:
    """Normalize common Arabic spelling variants so typing always matches."""
    if not text:
        return ""
    s = text.strip().lower()
    # Remove Arabic diacritics (tashkeel) and tatweel
    s = re.sub(r"[\u064B-\u065F\u0670\u0640]", "", s)
    # Remove extra internal whitespace
    s = re.sub(r"\s+", " ", s)
    # Normalize Alef variants (أ إ آ ٱ -> ا)
    s = re.sub(r"[أإآٱ]", "ا", s)
    # Normalize Taa Marbuta (ة -> ه)
    s = s.replace("ة", "ه")
    # Normalize Alef Maksura (ى -> ي)
    s = s.replace("ى", "ي")
    return s


NORMALIZED_MAP = {normalize_arabic(name): name for name in PARTICIPANTS}


def build_derangement(names: list[str], seed: str) -> dict[str, str]:
    """Deterministically generate a valid Secret Santa single-cycle derangement."""
    digest = hashlib.sha256(f"pairs::{seed}".encode("utf-8")).digest()
    rng = random.Random(int.from_bytes(digest, "big"))

    shuffled = list(names)
    rng.shuffle(shuffled)
    n = len(shuffled)
    return {shuffled[i]: shuffled[(i + 1) % n] for i in range(n)}


def build_pins(names: list[str], seed: str) -> dict[str, str]:
    """Deterministically generate a unique 4-digit secret code per person.

    Using a separate hash domain ensures codes stay consistent across Render
    free-tier restarts without exposing any pairing order.
    """
    digest = hashlib.sha256(f"pins::{seed}".encode("utf-8")).digest()
    rng = random.Random(int.from_bytes(digest, "big"))

    used: set[str] = set()
    pins: dict[str, str] = {}
    for name in names:
        while True:
            code = f"{rng.randint(1000, 9999)}"
            if code not in used:
                used.add(code)
                pins[name] = code
                break
    return pins


ASSIGNMENTS = build_derangement(PARTICIPANTS, SECRET_SEED)
PINS = build_pins(PARTICIPANTS, SECRET_SEED)


@app.route("/")
def index():
    return render_template("index.html", participants=PARTICIPANTS)


@app.route("/api/draw", methods=["POST"])
def draw():
    data = request.get_json(silent=True) or {}
    raw_name = str(data.get("name", "")).strip()
    raw_pin = re.sub(r"\s+", "", str(data.get("pin", "")).strip())

    if not raw_name or not raw_pin:
        return jsonify({"error": "Please enter both your name and your 4-digit secret code."}), 400

    canonical = NORMALIZED_MAP.get(normalize_arabic(raw_name))
    expected_pin = PINS.get(canonical, "") if canonical else ""

    if not canonical or not hmac.compare_digest(raw_pin, expected_pin):
        return (
            jsonify(
                {
                    "error": "Incorrect name or secret code. Double-check the code sent to you on WhatsApp."
                }
            ),
            403,
        )

    recipient = ASSIGNMENTS[canonical]
    return jsonify(
        {
            "giver": canonical,
            "recipient": recipient,
        }
    )


@app.route("/organizer", methods=["GET", "POST"])
def organizer():
    error = None
    authorized = False
    submitted_key = ""

    if request.method == "POST":
        submitted_key = str(request.form.get("admin_key", "")).strip()
    else:
        submitted_key = str(request.args.get("key", "")).strip()

    if submitted_key:
        if hmac.compare_digest(submitted_key, ADMIN_KEY):
            authorized = True
        else:
            error = "Wrong organizer password. Check ADMIN_KEY in Render."

    base_url = request.host_url.rstrip("/")
    entries = [{"name": name, "pin": PINS[name]} for name in PARTICIPANTS]

    return render_template(
        "organizer.html",
        authorized=authorized,
        error=error,
        entries=entries,
        base_url=base_url,
    )


@app.route("/health")
def health():
    return jsonify({"status": "ok", "count": len(PARTICIPANTS)})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
