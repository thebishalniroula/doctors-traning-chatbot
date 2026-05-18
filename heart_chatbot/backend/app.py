from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle, json, uuid, sqlite3, os, bcrypt, jwt
from datetime import datetime, timedelta, timezone
from functools import wraps
from patient_generator import PatientGenerator
from nlp_engine import NLPEngine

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
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS doctors (
        id TEXT PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL, created_at TEXT NOT NULL)""")
    c.execute("""CREATE TABLE IF NOT EXISTS sessions (
        id TEXT PRIMARY KEY, doctor_id TEXT NOT NULL, title TEXT,
        created_at TEXT, patient_data TEXT, diagnosis TEXT,
        FOREIGN KEY (doctor_id) REFERENCES doctors(id))""")
    c.execute("""CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT NOT NULL,
        role TEXT NOT NULL, content TEXT NOT NULL, timestamp TEXT NOT NULL,
        FOREIGN KEY (session_id) REFERENCES sessions(id))""")
    conn.commit()
    conn.close()

init_db()
nlp_engine = NLPEngine(metadata)
patient_gen = PatientGenerator(metadata)

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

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
        conn.close()
        return jsonify({"error": "An account with this email already exists"}), 409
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
    doctor = conn.execute("SELECT * FROM doctors WHERE email=?", (email,)).fetchone()
    conn.close()
    if not doctor or not bcrypt.checkpw(password.encode(), doctor["password_hash"].encode()):
        return jsonify({"error": "Invalid email or password"}), 401
    token = create_token(doctor["id"], doctor["email"], doctor["name"])
    return jsonify({"token": token, "doctor": {"id": doctor["id"], "name": doctor["name"], "email": doctor["email"]}})

@app.route("/api/auth/me", methods=["GET"])
@require_auth
def me():
    return jsonify({"id": request.doctor_id, "name": request.doctor_name, "email": request.doctor_email})

@app.route("/api/sessions", methods=["GET"])
@require_auth
def list_sessions():
    conn = get_db()
    sessions = conn.execute(
        "SELECT id, title, created_at, diagnosis FROM sessions WHERE doctor_id=? ORDER BY created_at DESC",
        (request.doctor_id,)).fetchall()
    conn.close()
    return jsonify([dict(s) for s in sessions])

@app.route("/api/sessions/new", methods=["POST"])
@require_auth
def new_session():
    session_id = str(uuid.uuid4())
    patient_data = patient_gen.generate_patient()
    created_at = datetime.now().isoformat()
    title = f"Patient #{session_id[:6].upper()}"
    conn = get_db()
    conn.execute("INSERT INTO sessions (id, doctor_id, title, created_at, patient_data, diagnosis) VALUES (?,?,?,?,?,?)",
                 (session_id, request.doctor_id, title, created_at, json.dumps(patient_data), None))
    opening = nlp_engine.generate_patient_opening(patient_data)
    conn.execute("INSERT INTO messages (session_id, role, content, timestamp) VALUES (?,?,?,?)",
                 (session_id, "patient", opening, datetime.now().isoformat()))
    conn.commit()
    conn.close()
    return jsonify({"session_id": session_id, "title": title, "created_at": created_at, "opening_message": opening})

@app.route("/api/sessions/<session_id>/messages", methods=["GET"])
@require_auth
def get_messages(session_id):
    conn = get_db()
    session = conn.execute("SELECT * FROM sessions WHERE id=? AND doctor_id=?",
                           (session_id, request.doctor_id)).fetchone()
    if not session:
        conn.close()
        return jsonify({"error": "Session not found"}), 404
    messages = conn.execute("SELECT role, content, timestamp FROM messages WHERE session_id=? ORDER BY id ASC",
                            (session_id,)).fetchall()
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
    session = conn.execute("SELECT * FROM sessions WHERE id=? AND doctor_id=?",
                           (session_id, request.doctor_id)).fetchone()
    if not session:
        conn.close()
        return jsonify({"error": "Session not found"}), 404
    patient_data = json.loads(session["patient_data"])
    conn.execute("INSERT INTO messages (session_id, role, content, timestamp) VALUES (?,?,?,?)",
                 (session_id, "doctor", doctor_message, datetime.now().isoformat()))
    history = conn.execute("SELECT role, content FROM messages WHERE session_id=? ORDER BY id ASC",
                           (session_id,)).fetchall()
    response = nlp_engine.generate_response(doctor_message, patient_data, [dict(h) for h in history])
    diagnosis_result = None
    if nlp_engine.is_diagnosis_statement(doctor_message):
        features = patient_gen.get_model_features(patient_data)
        prediction = model.predict([features])[0]
        proba = model.predict_proba([features])[0]
        actual = "Heart Disease" if prediction == 1 else "Normal"
        confidence = round(max(proba) * 100, 1)
        diagnosis_result = {"actual": actual, "confidence": confidence,
                            "correct": nlp_engine.check_diagnosis(doctor_message, actual)}
        conn.execute("UPDATE sessions SET diagnosis=? WHERE id=?", (actual, session_id))
    conn.execute("INSERT INTO messages (session_id, role, content, timestamp) VALUES (?,?,?,?)",
                 (session_id, "patient", response, datetime.now().isoformat()))
    conn.commit()
    conn.close()
    return jsonify({"response": response, "diagnosis_result": diagnosis_result})

@app.route("/api/sessions/<session_id>/reveal", methods=["POST"])
@require_auth
def reveal_diagnosis(session_id):
    conn = get_db()
    session = conn.execute("SELECT * FROM sessions WHERE id=? AND doctor_id=?",
                           (session_id, request.doctor_id)).fetchone()
    if not session:
        conn.close()
        return jsonify({"error": "Session not found"}), 404
    patient_data = json.loads(session["patient_data"])
    features = patient_gen.get_model_features(patient_data)
    prediction = model.predict([features])[0]
    proba = model.predict_proba([features])[0]
    actual = "Heart Disease" if prediction == 1 else "Normal"
    confidence = round(max(proba) * 100, 1)
    conn.execute("UPDATE sessions SET diagnosis=? WHERE id=?", (actual, session_id))
    conn.commit()
    conn.close()
    return jsonify({"actual": actual, "confidence": confidence, "patient_data": patient_data})

if __name__ == "__main__":
    app.run(debug=True, port=5000)