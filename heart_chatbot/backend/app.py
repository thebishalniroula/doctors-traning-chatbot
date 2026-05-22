from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle, json, uuid, sqlite3, os, bcrypt, jwt
from datetime import datetime, timedelta, timezone
from functools import wraps
from patient_generator import PatientGenerator
from nlp_engine import NLPEngine
import os

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

JWT_SECRET = os.environ.get("JWT_SECRET", "cardiotrain-secret-key-change-in-prod")
JWT_EXPIRY_HOURS = 24

with open("model_Random_Forest.pkl", "rb") as f:
    model = pickle.load(f)
with open("metadata.json", "r") as f:
    metadata = json.load(f)

DB_PATH = "chatbot.db"

def init_db():
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.execute("PRAGMA journal_mode=WAL")
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS doctors (
        id TEXT PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL, created_at TEXT NOT NULL)""")
    c.execute("""CREATE TABLE IF NOT EXISTS sessions (
        id TEXT PRIMARY KEY, doctor_id TEXT NOT NULL, title TEXT,
        created_at TEXT, patient_data TEXT, diagnosis TEXT,
        doctor_diagnosis TEXT, is_correct INTEGER,
        FOREIGN KEY (doctor_id) REFERENCES doctors(id))""")
    c.execute("""CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT NOT NULL,
        role TEXT NOT NULL, content TEXT NOT NULL, timestamp TEXT NOT NULL,
        FOREIGN KEY (session_id) REFERENCES sessions(id))""")
    conn.commit()
    conn.close()

def migrate_db():
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.execute("PRAGMA journal_mode=WAL")
    c = conn.cursor()
    existing_cols = [row[1] for row in c.execute("PRAGMA table_info(sessions)").fetchall()]
    if "doctor_diagnosis" not in existing_cols:
        c.execute("ALTER TABLE sessions ADD COLUMN doctor_diagnosis TEXT")
    if "is_correct" not in existing_cols:
        c.execute("ALTER TABLE sessions ADD COLUMN is_correct INTEGER")
    conn.commit()
    conn.close()

init_db()
migrate_db()
nlp_engine = NLPEngine(metadata)
patient_gen = PatientGenerator(metadata)

def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")   # allows concurrent reads + one writer
    conn.execute("PRAGMA busy_timeout=30000") # wait up to 30s before giving up
    return conn

#  Diagnosis explainer 
def build_diagnosis_explanation(patient_data, actual, confidence):
    """
    Returns a structured explanation dict:
      - verdict_label: short label like "Stable CAD (likely)" or "Low Cardiac Risk"
      - reason_summary: 1-sentence plain English
      - risk_factors: list of {label, value, flag} -the KEY clinical findings
      - protective_factors: list of {label, value} -things in the patient's favour
      - recommendation: what the doctor should do next
    """
    p = patient_data
    risk_factors = []
    protective_factors = []

    #  Chest pain type 
    cp = p["chest_pain_label"]
    cp_num = p["chest_pain_type"]
    if cp_num == 4:
        risk_factors.append({"label": "Chest Pain Type", "value": "Asymptomatic (silent ischaemia risk)", "flag": "high"})
    elif cp_num == 1:
        risk_factors.append({"label": "Chest Pain Type", "value": "Typical Angina -classic cardiac pattern", "flag": "high"})
    elif cp_num == 2:
        risk_factors.append({"label": "Chest Pain Type", "value": "Atypical Angina -possible cardiac origin", "flag": "medium"})
    else:
        protective_factors.append({"label": "Chest Pain Type", "value": "Non-anginal -less likely cardiac"})

    #  ST slope (highest importance: 0.19) 
    slope = p["st_slope_label"]
    slope_num = p["st_slope"]
    if slope_num == 2:
        risk_factors.append({"label": "ST Slope", "value": "Flat -strongly associated with ischaemia", "flag": "high"})
    elif slope_num == 3:
        risk_factors.append({"label": "ST Slope", "value": "Downsloping -high-risk ECG pattern", "flag": "high"})
    elif slope_num == 1:
        protective_factors.append({"label": "ST Slope", "value": "Upsloping -generally favourable"})
    else:
        protective_factors.append({"label": "ST Slope", "value": "Normal slope"})

    #  Oldpeak / ST depression (importance: 0.12) 
    oldpeak = p["oldpeak"]
    if oldpeak >= 2.0:
        risk_factors.append({"label": "ST Depression (Oldpeak)", "value": f"{oldpeak} mm -significant exercise-induced depression", "flag": "high"})
    elif oldpeak >= 1.0:
        risk_factors.append({"label": "ST Depression (Oldpeak)", "value": f"{oldpeak} mm -mild ST depression", "flag": "medium"})
    else:
        protective_factors.append({"label": "ST Depression (Oldpeak)", "value": f"{oldpeak} mm -minimal"})

    #  Max heart rate (importance: 0.12) 
    hr = p["max_heart_rate"]
    age = p["age"]
    predicted_max = 220 - age
    hr_pct = round((hr / predicted_max) * 100)
    if hr < 0.65 * predicted_max:
        risk_factors.append({"label": "Max Heart Rate", "value": f"{hr} bpm ({hr_pct}% of predicted max) -low exercise capacity", "flag": "high"})
    elif hr < 0.80 * predicted_max:
        risk_factors.append({"label": "Max Heart Rate", "value": f"{hr} bpm ({hr_pct}% of predicted max) -reduced", "flag": "medium"})
    else:
        protective_factors.append({"label": "Max Heart Rate", "value": f"{hr} bpm ({hr_pct}% of predicted max) -adequate"})

    #  Cholesterol (importance: 0.11) 
    chol = p["cholesterol"]
    if chol > 240:
        risk_factors.append({"label": "Cholesterol", "value": f"{chol} mg/dl -high (borderline high >200, high >240)", "flag": "high"})
    elif chol > 200:
        risk_factors.append({"label": "Cholesterol", "value": f"{chol} mg/dl -borderline high", "flag": "medium"})
    elif chol == 0:
        risk_factors.append({"label": "Cholesterol", "value": "Not measured -unknown risk factor", "flag": "medium"})
    else:
        protective_factors.append({"label": "Cholesterol", "value": f"{chol} mg/dl -within normal range"})

    #  Age (importance: 0.10) 
    if age >= 60:
        risk_factors.append({"label": "Age", "value": f"{age} years -elevated cardiovascular risk", "flag": "medium"})
    elif age >= 50:
        risk_factors.append({"label": "Age", "value": f"{age} years -moderate age-related risk", "flag": "low"})
    else:
        protective_factors.append({"label": "Age", "value": f"{age} years -younger age is protective"})

    #  Resting BP (importance: 0.08) 
    bp = p["resting_bp_s"]
    if bp >= 160:
        risk_factors.append({"label": "Resting BP", "value": f"{bp} mmHg -Stage 2 hypertension", "flag": "high"})
    elif bp >= 140:
        risk_factors.append({"label": "Resting BP", "value": f"{bp} mmHg -Stage 1 hypertension", "flag": "medium"})
    else:
        protective_factors.append({"label": "Resting BP", "value": f"{bp} mmHg -normal"})

    #  Exercise angina (importance: 0.07) 
    if p["exercise_angina_label"] == "Yes":
        risk_factors.append({"label": "Exercise-induced Angina", "value": "Present -key indicator of obstructive CAD", "flag": "high"})
    else:
        protective_factors.append({"label": "Exercise-induced Angina", "value": "Absent -less likely obstructive CAD"})

    #  Resting ECG (importance: 0.03) 
    ecg = p["resting_ecg_label"]
    if ecg == "Left ventricular hypertrophy":
        risk_factors.append({"label": "Resting ECG", "value": "Left ventricular hypertrophy -chronic pressure overload", "flag": "medium"})
    elif ecg == "Abnormality in ST-T wave":
        risk_factors.append({"label": "Resting ECG", "value": "ST-T wave abnormality -possible ischaemia", "flag": "medium"})
    else:
        protective_factors.append({"label": "Resting ECG", "value": "Normal"})

    #  Fasting blood sugar 
    if p["fasting_blood_sugar_label"] == "True (> 120 mg/dl)":
        risk_factors.append({"label": "Fasting Blood Sugar", "value": "> 120 mg/dl -elevated, possible diabetes", "flag": "medium"})
    else:
        protective_factors.append({"label": "Fasting Blood Sugar", "value": "Normal (< 120 mg/dl)"})

    #  Sex 
    if p["sex_label"] == "Male":
        risk_factors.append({"label": "Sex", "value": "Male -higher baseline cardiovascular risk", "flag": "low"})
    else:
        protective_factors.append({"label": "Sex", "value": "Female -relatively lower pre-menopausal risk"})

    #  Verdict label & summary 
    high_risks = [r for r in risk_factors if r["flag"] == "high"]
    n_high = len(high_risks)

    if actual == "Heart Disease":
        if n_high >= 4:
            verdict_label = "Obstructive CAD -High Probability"
            disease_type = "Coronary Artery Disease (CAD)"
        elif n_high >= 2:
            verdict_label = "Stable CAD -Moderate-High Probability"
            disease_type = "Coronary Artery Disease (CAD)"
        else:
            verdict_label = "Possible Cardiac Ischaemia"
            disease_type = "Ischaemic Heart Disease"

        summary = (
            f"The model predicts {disease_type} with {confidence}% confidence. "
            f"{n_high} high-risk clinical features were identified, "
            f"particularly {high_risks[0]['label'].lower() if high_risks else 'ST changes and angina patterns'}."
        )
        recommendation = (
            "Recommend: urgent cardiology referral, stress ECG or coronary angiography, "
            "optimise medical therapy (antiplatelet, statin, beta-blocker as indicated)."
        )
    else:
        if len(protective_factors) >= 4:
            verdict_label = "Low Cardiac Risk -Normal"
        else:
            verdict_label = "No Significant CAD Detected"
        disease_type = "No Heart Disease"
        summary = (
            f"The model predicts no significant heart disease with {confidence}% confidence. "
            f"Key cardiac markers including ST changes and exercise tolerance are within acceptable ranges."
        )
        recommendation = (
            "Recommend: routine follow-up, lifestyle optimisation "
            "(diet, exercise, smoking cessation), and annual cardiovascular risk review."
        )

    return {
        "verdict_label": verdict_label,
        "disease_type": disease_type,
        "reason_summary": summary,
        "risk_factors": risk_factors,
        "protective_factors": protective_factors,
        "recommendation": recommendation,
    }

def create_token(doctor_id, email, name):
    payload = {"sub": doctor_id, "email": email, "name": name,
               "exp": datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRY_HOURS),
               "iat": datetime.now(timezone.utc)}
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")

def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing or invalid token"}), 401
        token = auth_header.split(" ", 1)[1]
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401
        request.doctor_id = payload["sub"]
        request.doctor_name = payload["name"]
        request.doctor_email = payload["email"]
        return f(*args, **kwargs)
    return decorated

@app.route("/api/auth/register", methods=["POST"])
def register():
    data = request.json or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not name or not email or not password:
        return jsonify({"error": "Name, email and password are required"}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400
    if "@" not in email:
        return jsonify({"error": "Invalid email address"}), 400
    pw_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    doctor_id = str(uuid.uuid4())
    conn = get_db()
    try:
        conn.execute("INSERT INTO doctors (id, name, email, password_hash, created_at) VALUES (?,?,?,?,?)",
                     (doctor_id, name, email, pw_hash, datetime.now().isoformat()))
        conn.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "An account with this email already exists"}), 409
    finally:
        conn.close()
    token = create_token(doctor_id, email, name)
    return jsonify({"token": token, "doctor": {"id": doctor_id, "name": name, "email": email}}), 201

@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.json or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400
    conn = get_db()
    try:
        doctor = conn.execute("SELECT * FROM doctors WHERE email=?", (email,)).fetchone()
    finally:
        conn.close()
    if not doctor or not bcrypt.checkpw(password.encode(), doctor["password_hash"].encode()):
        return jsonify({"error": "Invalid email or password"}), 401
    token = create_token(doctor["id"], doctor["email"], doctor["name"])
    return jsonify({"token": token, "doctor": {"id": doctor["id"], "name": doctor["name"], "email": doctor["email"]}})

@app.route("/api/auth/me", methods=["GET"])
@require_auth
def me():
    return jsonify({"id": request.doctor_id, "name": request.doctor_name, "email": request.doctor_email})

@app.route("/api/auth/update", methods=["PUT"])
@require_auth
def update_profile():
    data = request.json or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    current_password = data.get("current_password") or ""
    new_password = data.get("new_password") or ""

    if not name or not email:
        return jsonify({"error": "Name and email are required"}), 400
    if "@" not in email:
        return jsonify({"error": "Invalid email address"}), 400

    conn = get_db()
    try:
        doctor = conn.execute("SELECT * FROM doctors WHERE id=?", (request.doctor_id,)).fetchone()
        if not doctor:
            return jsonify({"error": "Doctor not found"}), 404

        email_changed = email != doctor["email"]
        password_changed = bool(new_password)

        if (email_changed or password_changed):
            if not current_password:
                return jsonify({"error": "Current password is required"}), 400
            if not bcrypt.checkpw(current_password.encode(), doctor["password_hash"].encode()):
                return jsonify({"error": "Current password is incorrect"}), 401

        if password_changed and len(new_password) < 6:
            return jsonify({"error": "New password must be at least 6 characters"}), 400

        pw_hash = doctor["password_hash"]
        if password_changed:
            pw_hash = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt()).decode()

        try:
            conn.execute(
                "UPDATE doctors SET name=?, email=?, password_hash=? WHERE id=?",
                (name, email, pw_hash, request.doctor_id)
            )
            conn.commit()
        except sqlite3.IntegrityError:
            return jsonify({"error": "An account with this email already exists"}), 409

        new_token = create_token(request.doctor_id, email, name)
        return jsonify({"doctor": {"id": request.doctor_id, "name": name, "email": email}, "token": new_token})
    finally:
        conn.close()

@app.route("/api/sessions", methods=["GET"])
@require_auth
def list_sessions():
    conn = get_db()
    try:
        sessions = conn.execute(
            "SELECT id, title, created_at, diagnosis FROM sessions WHERE doctor_id=? ORDER BY created_at DESC",
            (request.doctor_id,)).fetchall()
    finally:
        conn.close()
    return jsonify([dict(s) for s in sessions])

@app.route("/api/patients/roster", methods=["GET"])
@require_auth
def patient_roster():
    n = min(int(request.args.get("n", 6)), 12)
    return jsonify([patient_gen.generate_patient() for _ in range(n)])

@app.route("/api/sessions/new", methods=["POST"])
@require_auth
def new_session():
    data = request.json or {}
    provided_patient = data.get("patient_data")

    session_id = str(uuid.uuid4())
    if provided_patient and isinstance(provided_patient, dict):
        patient_data = provided_patient
    else:
        patient_data = patient_gen.generate_patient()

    created_at = datetime.now().isoformat()
    patient_name = patient_data.get("name", "")
    title = patient_name if patient_name else f"Patient #{session_id[:6].upper()}"

    conn = get_db()
    try:
        conn.execute("INSERT INTO sessions (id, doctor_id, title, created_at, patient_data, diagnosis) VALUES (?,?,?,?,?,?)",
                     (session_id, request.doctor_id, title, created_at, json.dumps(patient_data), None))
        opening = nlp_engine.generate_patient_opening(patient_data)
        conn.execute("INSERT INTO messages (session_id, role, content, timestamp) VALUES (?,?,?,?)",
                     (session_id, "patient", opening, datetime.now().isoformat()))
        conn.commit()
    finally:
        conn.close()
    return jsonify({
        "session_id": session_id,
        "title": title,
        "created_at": created_at,
        "opening_message": opening,
        "patient_data": patient_data,
    })

@app.route("/api/sessions/<session_id>/messages", methods=["GET"])
@require_auth
def get_messages(session_id):
    conn = get_db()
    try:
        session = conn.execute("SELECT * FROM sessions WHERE id=? AND doctor_id=?",
                               (session_id, request.doctor_id)).fetchone()
        if not session:
            return jsonify({"error": "Session not found"}), 404
        messages = conn.execute("SELECT role, content, timestamp FROM messages WHERE session_id=? ORDER BY id ASC",
                                (session_id,)).fetchall()
    finally:
        conn.close()
    return jsonify({"messages": [dict(m) for m in messages],
                    "patient_data": json.loads(session["patient_data"]),
                    "diagnosis": session["diagnosis"]})

@app.route("/api/sessions/<session_id>/chat", methods=["POST"])
@require_auth
def chat(session_id):
    data = request.json or {}
    doctor_message = (data.get("message") or "").strip()
    if not doctor_message:
        return jsonify({"error": "Empty message"}), 400
    conn = get_db()
    try:
        session = conn.execute("SELECT * FROM sessions WHERE id=? AND doctor_id=?",
                               (session_id, request.doctor_id)).fetchone()
        if not session:
            return jsonify({"error": "Session not found"}), 404

        patient_data = json.loads(session["patient_data"])
        conn.execute("INSERT INTO messages (session_id, role, content, timestamp) VALUES (?,?,?,?)",
                     (session_id, "doctor", doctor_message, datetime.now().isoformat()))
        history = conn.execute("SELECT role, content FROM messages WHERE session_id=? ORDER BY id ASC",
                               (session_id,)).fetchall()

        diagnosis_result = None
        correct = False
        explanation = None

        if nlp_engine.is_diagnosis_statement(doctor_message):
            features = patient_gen.get_model_features(patient_data)
            prediction = model.predict([features])[0]
            proba = model.predict_proba([features])[0]
            actual = "Heart Disease" if prediction == 1 else "Normal"
            confidence = round(max(proba) * 100, 1)
            correct = nlp_engine.check_diagnosis(doctor_message, actual)
            explanation = build_diagnosis_explanation(patient_data, actual, confidence)
            explanation["actual"] = actual
            diagnosis_result = {
                "actual": actual, "confidence": confidence,
                "correct": correct, "explanation": explanation
            }
            doctor_diag = actual if correct else ("Heart Disease" if actual == "Normal" else "Normal")
            conn.execute(
                "UPDATE sessions SET diagnosis=?, doctor_diagnosis=?, is_correct=? WHERE id=?",
                (actual, doctor_diag, 1 if correct else 0, session_id)
            )

        response = nlp_engine.generate_response(
            doctor_message, patient_data, [dict(h) for h in history],
            correct=correct, explanation=explanation
        )

        conn.execute("INSERT INTO messages (session_id, role, content, timestamp) VALUES (?,?,?,?)",
                     (session_id, "patient", response, datetime.now().isoformat()))
        conn.commit()
    finally:
        conn.close()
    return jsonify({"response": response, "diagnosis_result": diagnosis_result})

@app.route("/api/sessions/<session_id>/reveal", methods=["POST"])
@require_auth
def reveal_diagnosis(session_id):
    conn = get_db()
    try:
        session = conn.execute("SELECT * FROM sessions WHERE id=? AND doctor_id=?",
                               (session_id, request.doctor_id)).fetchone()
        if not session:
            return jsonify({"error": "Session not found"}), 404
        patient_data = json.loads(session["patient_data"])
        features = patient_gen.get_model_features(patient_data)
        prediction = model.predict([features])[0]
        proba = model.predict_proba([features])[0]
        actual = "Heart Disease" if prediction == 1 else "Normal"
        confidence = round(max(proba) * 100, 1)
        conn.execute("UPDATE sessions SET diagnosis=? WHERE id=?", (actual, session_id))
        conn.commit()
    finally:
        conn.close()
    explanation = build_diagnosis_explanation(patient_data, actual, confidence)
    return jsonify({"actual": actual, "confidence": confidence, "patient_data": patient_data, "explanation": explanation})

@app.route("/api/sessions/<session_id>/suggestions", methods=["GET"])
@require_auth
def get_suggestions(session_id):
    conn = get_db()
    session = conn.execute(
        "SELECT * FROM sessions WHERE id=? AND doctor_id=?",
        (session_id, request.doctor_id)
    ).fetchone()
    if not session:
        conn.close()
        return jsonify({"error": "Session not found"}), 404

    patient_data = json.loads(session["patient_data"])
    history = conn.execute(
        "SELECT role, content FROM messages WHERE session_id=? ORDER BY id ASC",
        (session_id,)
    ).fetchall()
    history = [dict(h) for h in history]
    conn.close()

    # Get last doctor message
    last_doctor_msg = ""
    for msg in reversed(history):
        if msg["role"] == "doctor":
            last_doctor_msg = msg["content"]
            break

    suggestions = nlp_engine.get_suggested_questions(last_doctor_msg, patient_data, history)
    return jsonify({"suggestions": suggestions})


@app.route("/api/metrics", methods=["GET"])
@require_auth
def get_metrics():
    conn = get_db()
    try:
        sessions = conn.execute(
            """SELECT id, title, created_at, diagnosis, doctor_diagnosis, is_correct, patient_data
               FROM sessions WHERE doctor_id=? ORDER BY created_at DESC""",
            (request.doctor_id,)
        ).fetchall()
        msg_rows = conn.execute(
            """SELECT session_id, COUNT(*) as cnt FROM messages
               WHERE session_id IN (SELECT id FROM sessions WHERE doctor_id=?)
               GROUP BY session_id""",
            (request.doctor_id,)
        ).fetchall()
    finally:
        conn.close()

    msg_map = {r["session_id"]: r["cnt"] for r in msg_rows}
    sessions = [dict(s) for s in sessions]

    total = len(sessions)
    diagnosed = [s for s in sessions if s["doctor_diagnosis"] is not None]
    revealed  = [s for s in sessions if s["diagnosis"] is not None and s["doctor_diagnosis"] is None]
    correct   = [s for s in diagnosed if s["is_correct"] == 1]
    incorrect = [s for s in diagnosed if s["is_correct"] == 0]

    hd_sessions     = [s for s in diagnosed if s["diagnosis"] == "Heart Disease"]
    normal_sessions  = [s for s in diagnosed if s["diagnosis"] == "Normal"]
    hd_correct      = sum(1 for s in hd_sessions if s["is_correct"] == 1)
    normal_correct  = sum(1 for s in normal_sessions if s["is_correct"] == 1)

    false_positive = sum(1 for s in diagnosed if s["doctor_diagnosis"] == "Heart Disease" and s["diagnosis"] == "Normal")
    false_negative = sum(1 for s in diagnosed if s["doctor_diagnosis"] == "Normal" and s["diagnosis"] == "Heart Disease")

    # current correct streak (most recent first)
    streak = 0
    for s in diagnosed:
        if s["is_correct"] == 1:
            streak += 1
        else:
            break

    total_msgs = sum(msg_map.get(s["id"], 0) for s in sessions)
    avg_messages = round(total_msgs / max(total, 1), 1)

    def pct(num, denom):
        return round(num / denom * 100, 1) if denom else 0

    recent = []
    for s in diagnosed[:15]:
        p = json.loads(s["patient_data"])
        recent.append({
            "patient_name": p.get("name", "Unknown"),
            "actual": s["diagnosis"],
            "doctor_diagnosis": s["doctor_diagnosis"],
            "correct": bool(s["is_correct"]),
            "date": s["created_at"],
        })

    return jsonify({
        "total_sessions": total,
        "diagnosed_count": len(diagnosed),
        "revealed_count": len(revealed),
        "correct_count": len(correct),
        "incorrect_count": len(incorrect),
        "accuracy": pct(len(correct), len(diagnosed)),
        "streak": streak,
        "avg_messages": avg_messages,
        "disease_breakdown": {
            "Heart Disease": {
                "total": len(hd_sessions),
                "correct": hd_correct,
                "accuracy": pct(hd_correct, len(hd_sessions)),
            },
            "Normal": {
                "total": len(normal_sessions),
                "correct": normal_correct,
                "accuracy": pct(normal_correct, len(normal_sessions)),
            },
        },
        "false_positive": false_positive,
        "false_negative": false_negative,
        "recent": recent,
    })


if __name__ == "__main__":
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=True, host="0.0.0.0", port=port)
