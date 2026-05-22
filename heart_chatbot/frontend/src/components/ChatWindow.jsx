import React, { useState, useEffect, useRef } from "react";
import { useAuth } from "../utils/AuthContext";
import DiagnosisResult from "./DiagnosisResult";
import { PatientAvatar, SendIcon, SpinnerIcon } from "./Icons";

const TOPIC_QUESTIONS = {
  opening: [
    "Can you describe your chest pain or discomfort?",
    "How long have you been feeling this way?",
    "Do you get pain during exercise or physical activity?",
    "Is there any family history of heart disease?",
  ],
  chest_pain: [
    "Does the pain spread to your arm, jaw, or back?",
    "How long does each episode of pain last?",
    "Does it get worse when you breathe deeply?",
    "Do you get pain during exercise?",
  ],
  exercise: [
    "How far can you walk before the discomfort starts?",
    "Do you get short of breath during exercise?",
    "Does the pain go away quickly when you rest?",
    "Have you reduced your physical activity recently?",
  ],
  bp: [
    "Do you monitor your blood pressure at home?",
    "Have you been prescribed blood pressure medication?",
    "Do you get headaches or dizziness?",
    "How long have you had blood pressure issues?",
  ],
  cholesterol: [
    "Are you on any cholesterol-lowering medication?",
    "Have you made dietary changes for your cholesterol?",
    "Do you know your HDL and LDL levels?",
    "When was your last lipid panel done?",
  ],
  blood_sugar: [
    "Have you been formally diagnosed with diabetes?",
    "Are you on any diabetes medication?",
    "Do you check your blood sugar regularly?",
    "Do you follow a special diet for blood sugar?",
  ],
  heart_rate: [
    "Do you ever feel your heart racing or pounding?",
    "Have you had a stress test done?",
    "Do you experience palpitations at rest?",
    "Does your heart rate feel irregular?",
  ],
  ecg: [
    "When was your last ECG done?",
    "Were you referred to a cardiologist after the ECG?",
    "Have you had an echocardiogram?",
    "Did the doctor explain the ECG results?",
  ],
  family: [
    "At what age did your family member have heart problems?",
    "Do your siblings have any heart disease?",
    "Does diabetes also run in your family?",
    "Have you had a cardiovascular risk assessment?",
  ],
  medication: [
    "Have you had side effects from heart medications?",
    "Do you take aspirin or blood thinners regularly?",
    "Are you taking any supplements?",
    "Do you ever miss doses?",
  ],
  smoking: [
    "How many cigarettes did you smoke per day?",
    "How long ago did you quit or start?",
    "Do you drink alcohol regularly?",
    "Do you exercise regularly?",
  ],
  symptoms: [
    "Have you had swelling in your legs or ankles?",
    "Do you feel dizzy or lightheaded?",
    "Have you ever fainted?",
    "Do you wake at night with shortness of breath?",
  ],
};

function detectTopic(msg) {
  const m = (msg || "").toLowerCase();
  if (m.includes("chest") || m.includes("pain") || m.includes("discomfort") || m.includes("pressure") || m.includes("tightness")) return "chest_pain";
  if (m.includes("exercise") || m.includes("walk") || m.includes("exertion") || m.includes("stairs") || m.includes("activity")) return "exercise";
  if (m.includes("blood pressure") || m.includes(" bp") || m.includes("systolic") || m.includes("hypertension")) return "bp";
  if (m.includes("cholesterol") || m.includes("lipid") || m.includes("ldl") || m.includes("hdl")) return "cholesterol";
  if (m.includes("blood sugar") || m.includes("glucose") || m.includes("diabetes") || m.includes("fasting")) return "blood_sugar";
  if (m.includes("heart rate") || m.includes("pulse") || m.includes("palpitation") || m.includes("beats")) return "heart_rate";
  if (m.includes("ecg") || m.includes("ekg") || m.includes("electrocardiogram") || m.includes("rhythm")) return "ecg";
  if (m.includes("family") || m.includes("father") || m.includes("mother") || m.includes("hereditary")) return "family";
  if (m.includes("medication") || m.includes("medicine") || m.includes("drug") || m.includes("tablet") || m.includes("pill")) return "medication";
  if (m.includes("smok") || m.includes("cigarette") || m.includes("tobacco")) return "smoking";
  if (m.includes("symptom") || m.includes("swelling") || m.includes("dizzy")) return "symptoms";
  return null;
}

function buildSuggestions(history) {
  const drMsgs = history.filter((m) => m.role === "doctor");
  if (drMsgs.length === 0) return TOPIC_QUESTIONS.opening;
  const lastMsg = drMsgs[drMsgs.length - 1].content;
  const currentTopic = detectTopic(lastMsg);
  const covered = new Set(drMsgs.map((m) => detectTopic(m.content)).filter(Boolean));
  const allTopics = ["chest_pain", "exercise", "bp", "cholesterol", "blood_sugar", "heart_rate", "ecg", "family", "medication", "smoking", "symptoms"];
  const result = [];
  if (currentTopic && TOPIC_QUESTIONS[currentTopic]) {
    result.push(TOPIC_QUESTIONS[currentTopic][0]);
    if (TOPIC_QUESTIONS[currentTopic][1]) result.push(TOPIC_QUESTIONS[currentTopic][1]);
  }
  for (const t of allTopics) {
    if (result.length >= 4) break;
    if (!covered.has(t) && t !== currentTopic) result.push(TOPIC_QUESTIONS[t][0]);
  }
  const fallbacks = [
    "Have you had recent hospital visits?",
    "Is there anything else I should know?",
    "Do you have medication allergies?",
    "How has your energy been lately?",
  ];
  for (const f of fallbacks) {
    if (result.length >= 4) break;
    if (!result.includes(f)) result.push(f);
  }
  return result.slice(0, 4);
}

function SuggestedQuestions({ questions, onSelect }) {
  if (!questions || questions.length === 0) return null;
  return (
    <div className="suggestions-wrapper">
      <div className="suggestions-label">Suggested questions</div>
      <div className="suggestions-grid">
        {questions.map((q, i) => (
          <button key={i} className="suggestion-btn" onClick={() => onSelect(q)}>
            {q}
          </button>
        ))}
      </div>
    </div>
  );
}

function MessageBubble({ message }) {
  const isDoctor = message.role === "doctor";
  const time = new Date(message.timestamp).toLocaleTimeString("en-AU", {
    hour: "2-digit",
    minute: "2-digit",
  });
  return (
    <div className={"msg-row " + (isDoctor ? "msg-row--doctor" : "msg-row--patient")}>
      {!isDoctor && (
        <div className="msg-avatar">
          <PatientAvatar size={32} />
        </div>
      )}
      <div className={"msg-bubble " + (isDoctor ? "msg-bubble--doctor" : "msg-bubble--patient")}>
        <div className="msg-role">{isDoctor ? "You" : "Patient"}</div>
        <div className="msg-text">{message.content}</div>
        <div className="msg-time">{time}</div>
      </div>
    </div>
  );
}

export default function ChatWindow({ sessionId, onSessionUpdate, onPatientLoaded }) {
  const { authFetch } = useAuth();
  const [messages, setMessages] = useState([]);
  const [patientData, setPatientData] = useState(null);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [diagnosisResult, setDiagnosisResult] = useState(null);
  const [revealedDiagnosis, setRevealedDiagnosis] = useState(null);
  const [sessionDiagnosis, setSessionDiagnosis] = useState(null);
  const [suggestions, setSuggestions] = useState(TOPIC_QUESTIONS.opening);
  const inputRef = useRef(null);
  const bottomRef = useRef(null);

  useEffect(() => { loadMessages(); }, [sessionId]);
  useEffect(() => {
    if (bottomRef.current)
      bottomRef.current.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending, suggestions]);

  async function loadMessages() {
    try {
      const res = await authFetch("/sessions/" + sessionId + "/messages");
      const data = await res.json();
      const msgs = data.messages || [];
      setMessages(msgs);
      setPatientData(data.patient_data);
      if (onPatientLoaded) onPatientLoaded(data.patient_data);
      setSessionDiagnosis(data.diagnosis);
      setDiagnosisResult(null);
      setRevealedDiagnosis(null);
      setSuggestions(buildSuggestions(msgs));
    } catch (err) {
      console.error(err);
    }
  }

  async function sendMessage(e) {
    e.preventDefault();
    if (!input.trim() || sending) return;
    const text = input.trim();
    const newMessages = [
      ...messages,
      { role: "doctor", content: text, timestamp: new Date().toISOString() },
    ];
    setMessages(newMessages);
    setInput("");
    setSending(true);
    setSuggestions([]);
    try {
      const res = await authFetch("/sessions/" + sessionId + "/chat", {
        method: "POST",
        body: JSON.stringify({ message: text }),
      });
      const data = await res.json();
      const allMessages = [
        ...newMessages,
        { role: "patient", content: data.response, timestamp: new Date().toISOString() },
      ];
      setMessages(allMessages);
      if (data.diagnosis_result) {
        setDiagnosisResult(data.diagnosis_result);
        setSessionDiagnosis(data.diagnosis_result.actual);
        setSuggestions([]);
        onSessionUpdate();
      } else {
        setSuggestions(buildSuggestions(allMessages));
      }
    } catch (err) {
      console.error(err);
    } finally {
      setSending(false);
    }
  }

  async function revealDiagnosis() {
    try {
      const res = await authFetch("/sessions/" + sessionId + "/reveal", { method: "POST" });
      const data = await res.json();
      setRevealedDiagnosis(data);
      setSessionDiagnosis(data.actual);
      setSuggestions([]);
      onSessionUpdate();
    } catch (err) {
      console.error(err);
    }
  }

  const patientName = patientData?.name || "Patient";
  const patientSubtitle = patientData
    ? `${patientData.age} yrs · ${patientData.sex_label}`
    : "Loading…";

  return (
    <div className="chat-window">
      <div className="chat-header">
        <div className="chat-header-patient">
          <PatientAvatar size={38} female={patientData?.sex === 0} />
          <div>
            <div className="chat-header-name">{patientName}</div>
            <div className="chat-header-meta">{patientSubtitle}</div>
          </div>
        </div>
        <div className="chat-header-right">
          {sessionDiagnosis && (
            <span
              className={
                "ch-diagnosis-badge " +
                (sessionDiagnosis === "Heart Disease" ? "badge-disease" : "badge-normal")
              }
            >
              {sessionDiagnosis}
            </span>
          )}
          {!revealedDiagnosis && !sessionDiagnosis && (
            <button className="btn-reveal" onClick={revealDiagnosis}>
              Reveal Diagnosis
            </button>
          )}
        </div>
      </div>

      <div className="chat-body">
        <div className="messages-scroll">
          <div className="messages-inner">
            {messages.map((msg, i) => (
              <MessageBubble key={i} message={msg} />
            ))}
            {sending && (
              <div className="msg-row msg-row--patient">
                <div className="msg-avatar">
                  <PatientAvatar size={32} female={patientData?.sex === 0} />
                </div>
                <div className="msg-bubble msg-bubble--patient typing-indicator">
                  <span />
                  <span />
                  <span />
                </div>
              </div>
            )}
            <div ref={bottomRef} />
          </div>
        </div>

        {diagnosisResult && (
          <DiagnosisResult
            result={diagnosisResult}
            onDismiss={() => setDiagnosisResult(null)}
          />
        )}

        {revealedDiagnosis && (
          <div
            className={
              "revealed-banner " +
              (revealedDiagnosis.actual === "Heart Disease" ? "disease" : "normal")
            }
          >
            <div className="revealed-icon-wrap">
              {revealedDiagnosis.actual === "Heart Disease" ? (
                <svg width="22" height="22" viewBox="0 0 20 20" fill="none">
                  <circle cx="10" cy="10" r="10" fill="#d97706" />
                  <line x1="10" y1="5" x2="10" y2="12" stroke="#fff" strokeWidth="2" strokeLinecap="round" />
                  <circle cx="10" cy="15" r="1.2" fill="#fff" />
                </svg>
              ) : (
                <svg width="22" height="22" viewBox="0 0 20 20" fill="none">
                  <circle cx="10" cy="10" r="10" fill="#16a34a" />
                  <polyline points="5,10 8.5,13.5 15,7" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                </svg>
              )}
            </div>
            <div>
              <strong>Actual: {revealedDiagnosis.actual}</strong>
              <div className="revealed-confidence">
                Model confidence: {revealedDiagnosis.confidence}%
              </div>
            </div>
          </div>
        )}

        {!sending && !sessionDiagnosis && (
          <SuggestedQuestions
            questions={suggestions}
            onSelect={(q) => {
              setInput(q);
              if (inputRef.current) inputRef.current.focus();
            }}
          />
        )}

        <form className="chat-input-form" onSubmit={sendMessage}>
          <div className="chat-input-wrap">
            <input
              ref={inputRef}
              className="chat-input"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask the patient a question…"
              disabled={sending}
              autoFocus
            />
            <button
              type="submit"
              className="btn-send"
              disabled={!input.trim() || sending}
            >
              {sending ? (
                <SpinnerIcon size={17} color="#fff" />
              ) : (
                <SendIcon size={16} color="#fff" />
              )}
            </button>
          </div>
          <div className="input-hint">
            To end: type{" "}
            <strong>"I diagnose you with heart disease"</strong> or{" "}
            <strong>"patient is normal"</strong>
          </div>
        </form>
      </div>
    </div>
  );
}
