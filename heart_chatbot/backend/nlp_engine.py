import random
import re

class NLPEngine:
    def __init__(self, metadata):
        self.metadata = metadata

    def generate_patient_opening(self, patient_data):
        age = patient_data["age"]
        sex = patient_data["sex_label"]
        cp = patient_data["chest_pain_label"]

        openings = []

        if cp == "Typical Angina":
            openings = [
                f"Good morning, Doctor. I've been having this squeezing chest pain that comes and goes, especially when I climb stairs. I'm {age} years old and it's been worrying me quite a bit.",
                f"Hello Doctor. I'm {age} and I've been experiencing tight chest pain, mostly during physical activity. My wife insisted I come see you.",
            ]
        elif cp == "Atypical Angina":
            openings = [
                f"Hi Doctor. I'm {age} years old. I've been having some chest discomfort -it's not exactly painful, more like a pressure or burning sensation. Comes and goes randomly.",
                f"Hello. I'm {age}. I've had some strange chest feelings lately, sometimes sharp, sometimes just uncomfortable. Not sure if it's serious.",
            ]
        elif cp == "Non-anginal Pain":
            openings = [
                f"Good day Doctor. I've been having chest pain that doesn't seem related to exercise -sometimes it happens when I'm just sitting. I'm {age}.",
                f"Hi, I'm {age} years old. I've had some chest discomfort that seems to come and go randomly. My GP told me to get it checked out.",
            ]
        else:  # Asymptomatic
            openings = [
                f"Hello Doctor. I'm {age} years old. I came in for a general check-up. I feel mostly fine but my family has a history of heart problems so I wanted to be cautious.",
                f"Hi. I'm {age}. No major complaints honestly -just a routine check. Though I have been feeling a bit more tired than usual.",
            ]

        return random.choice(openings)

    def generate_response(self, doctor_msg, patient_data, history):
        msg_lower = doctor_msg.lower()

        # Detect what the doctor is asking about
        if any(w in msg_lower for w in ["chest pain", "chest", "pain", "discomfort", "pressure", "tightness"]):
            return self._respond_chest_pain(patient_data)

        elif any(w in msg_lower for w in ["age", "old", "how old", "years"]):
            return f"I'm {patient_data['age']} years old."

        elif any(w in msg_lower for w in ["blood pressure", "bp", "systolic"]):
            return self._respond_bp(patient_data)

        elif any(w in msg_lower for w in ["cholesterol", "lipid", "fat"]):
            return self._respond_cholesterol(patient_data)

        elif any(w in msg_lower for w in ["blood sugar", "fasting", "diabetes", "glucose"]):
            return self._respond_blood_sugar(patient_data)

        elif any(w in msg_lower for w in ["heart rate", "pulse", "beats", "max heart"]):
            return self._respond_heart_rate(patient_data)

        elif any(w in msg_lower for w in ["exercise", "physical", "exertion", "walk", "activity", "stairs", "sport"]):
            return self._respond_exercise(patient_data)

        elif any(w in msg_lower for w in ["ecg", "ekg", "electrocardiogram", "heart rhythm", "rhythm"]):
            return self._respond_ecg(patient_data)

        elif any(w in msg_lower for w in ["slope", "st segment", "st depression", "oldpeak"]):
            return self._respond_st(patient_data)

        elif any(w in msg_lower for w in ["smoke", "smoking", "cigarette", "tobacco"]):
            return self._respond_lifestyle(patient_data, "smoke")

        elif any(w in msg_lower for w in ["family", "history", "father", "mother", "hereditary"]):
            return self._respond_family(patient_data)

        elif any(w in msg_lower for w in ["symptom", "feeling", "feel", "complain", "problem", "issue"]):
            return self._respond_general_symptoms(patient_data)

        elif any(w in msg_lower for w in ["medication", "medicine", "drug", "tablet", "pill", "taking"]):
            return self._respond_medication(patient_data)

        elif any(w in msg_lower for w in ["thank", "thanks", "okay", "ok", "alright", "understand", "noted"]):
            return random.choice([
                "Okay, Doctor. Is there anything else you'd like to know?",
                "Understood. Please let me know if you need more information.",
                "Sure. Feel free to ask me anything else.",
                "Of course. I hope that helps.",
            ])

        elif self.is_diagnosis_statement(doctor_msg):
            return self._respond_to_diagnosis(doctor_msg, patient_data)

        elif any(w in msg_lower for w in ["how are you", "how do you feel", "feeling today"]):
            return self._respond_general_wellbeing(patient_data)

        else:
            return self._respond_fallback(patient_data, history)

    def _respond_chest_pain(self, p):
        cp = p["chest_pain_label"]
        responses = {
            "Typical Angina": [
                "The chest pain feels like a squeezing or pressure -it usually comes on when I'm exerting myself, like walking uphill or climbing stairs. It goes away after I rest for a few minutes.",
                "It's a tightening feeling in the centre of my chest. Happens mostly during physical activity, occasionally after a heavy meal.",
            ],
            "Atypical Angina": [
                "It's more of a burning or aching sensation rather than crushing pain. Doesn't always coincide with exercise -sometimes it happens at rest too.",
                "The pain is somewhat diffuse -hard to pinpoint. It doesn't quite match the typical heart attack descriptions I've read about.",
            ],
            "Non-anginal Pain": [
                "The chest pain is more of a stabbing or sharp sensation. It's localised and gets worse when I press on my chest or take a deep breath.",
                "It tends to happen randomly -no clear trigger. Sometimes worse after eating, or when I'm anxious.",
            ],
            "Asymptomatic": [
                "Honestly, I don't really have chest pain. I'm here more for a check-up. Maybe some occasional mild discomfort but nothing alarming.",
                "No significant chest pain, Doctor. I feel generally okay, just a bit of fatigue now and then.",
            ],
        }
        return random.choice(responses.get(cp, ["I've had some chest discomfort, Doctor. It comes and goes."]))

    def _respond_bp(self, p):
        bp = p["resting_bp_s"]
        if bp > 140:
            return f"My last reading at home was around {bp} mmHg systolic. I know it's been a bit high. I've been told to monitor it."
        elif bp > 120:
            return f"My blood pressure has been around {bp} systolic, slightly elevated I've been told."
        else:
            return f"My blood pressure is usually around {bp} systolic -I've been told that's fairly normal."

    def _respond_cholesterol(self, p):
        chol = p["cholesterol"]
        if chol == 0:
            return "I haven't had my cholesterol checked recently, Doctor."
        elif chol > 240:
            return f"My cholesterol was measured at {chol} mg/dl a few months ago. My GP mentioned it was high but I haven't started medication yet."
        elif chol > 200:
            return f"My last cholesterol reading was {chol} mg/dl -borderline I think. I've been trying to watch my diet."
        else:
            return f"My cholesterol is around {chol} mg/dl -within normal range from what I was told."

    def _respond_blood_sugar(self, p):
        fbs = p["fasting_blood_sugar_label"]
        if fbs == "True (> 120 mg/dl)":
            return "Yes, my fasting blood sugar has been elevated -above 120 mg/dl the last time I checked. I'm being monitored for prediabetes."
        else:
            return "My fasting blood sugar is normal as far as I know -below 120 mg/dl. No diabetes concerns raised by my doctor."

    def _respond_heart_rate(self, p):
        hr = p["max_heart_rate"]
        return f"During my last stress test, my maximum heart rate reached around {hr} beats per minute. I'm not sure if that's good or bad."

    def _respond_exercise(self, p):
        ea = p["exercise_angina_label"]
        oldpeak = p["oldpeak"]
        if ea == "Yes":
            return f"Yes, I do get chest discomfort during exercise. It usually eases when I stop. The discomfort is quite noticeable -I've been avoiding intense activity because of it."
        else:
            return f"I can exercise without chest pain. Though I do get a bit short of breath faster than I used to. I walk about 30 minutes most days."

    def _respond_ecg(self, p):
        ecg = p["resting_ecg_label"]
        responses = {
            "Normal": "I had an ECG done last year and they said it was normal.",
            "Abnormality in ST-T wave": "My previous ECG showed some ST-T wave changes -the doctor mentioned something about it but didn't explain fully.",
            "Left ventricular hypertrophy": "I was told my ECG showed some left ventricular changes. They put me on monitoring."
        }
        return responses.get(ecg, "I've had ECGs done before but I'm not sure of the exact results.")

    def _respond_st(self, p):
        slope = p["st_slope_label"]
        oldpeak = p["oldpeak"]
        return f"I'm not entirely sure what that means technically, Doctor. From my last test, I was told there was an ST reading of {oldpeak}. The slope was described as '{slope.lower()}' if I remember correctly."

    def _respond_lifestyle(self, p, topic):
        if topic == "smoke":
            return random.choice([
                "I smoked for about 10 years but quit 5 years ago.",
                "No, I've never smoked. Neither does anyone in my household.",
                "I occasionally smoke socially -maybe a few cigarettes a week.",
            ])

    def _respond_family(self, p):
        return random.choice([
            "My father had a heart attack in his 60s. That's partly why I'm here.",
            "No major heart problems in my immediate family that I know of.",
            "My mother was diagnosed with hypertension. My older brother had some heart issues last year.",
        ])

    def _respond_medication(self, p):
        return random.choice([
            "I'm currently on amlodipine for blood pressure and a statin for cholesterol.",
            "Just aspirin for now. My doctor mentioned I might need more medication depending on the results.",
            "I'm not on any cardiac medications at the moment. Just general vitamins.",
            "I take metformin for my blood sugar, and recently started a beta-blocker.",
        ])

    def _respond_general_symptoms(self, p):
        cp = p["chest_pain_label"]
        ea = p["exercise_angina_label"]
        parts = []
        if cp != "Asymptomatic":
            parts.append("some chest discomfort")
        if ea == "Yes":
            parts.append("pain when I exercise")
        parts.append("occasional fatigue")
        if p["resting_bp_s"] > 140:
            parts.append("headaches which I think are from blood pressure")
        symptom_str = ", ".join(parts) if parts else "general fatigue and some shortness of breath"
        return f"Mainly {symptom_str}. Nothing that's stopped me from daily activities entirely, but concerning enough to visit you."

    def _respond_general_wellbeing(self, p):
        cp = p["chest_pain_label"]
        if cp == "Asymptomatic":
            return "I feel reasonably well, Doctor. A bit tired perhaps, but nothing alarming."
        else:
            return "Honestly, I've been a bit worried about these symptoms. I'm managing daily activities but not feeling 100%."

    def _respond_to_diagnosis(self, msg, p):
        return random.choice([
            "I see. What does that mean for me going forward, Doctor?",
            "Okay... that's a lot to take in. What are the next steps?",
            "Thank you for telling me. What treatment options do I have?",
            "I had a feeling it might be something like that. What should I do now?",
        ])

    def _respond_fallback(self, p, history):
        fallbacks = [
            "Could you explain what you mean by that? I want to make sure I'm giving you the right information.",
            "I'm not sure I fully understand the question, Doctor. Could you rephrase it?",
            "I want to be as helpful as possible -could you be more specific?",
            f"I'm {p['age']} years old and I've been experiencing these symptoms for a few weeks now. Is there something specific you'd like to know?",
            "I'll try to answer as best I can. What exactly would you like to know?",
        ]
        return random.choice(fallbacks)

    def is_diagnosis_statement(self, msg):
        msg_lower = msg.lower()
        diagnosis_patterns = [
            r"\bdiagnos(e|is|ed)\b",
            r"\bsuffer(ing)? from\b",
            r"\byou have\b",
            r"\bmy (assessment|conclusion|diagnosis)\b",
            r"\bheart disease\b",
            r"\bnormal\b.*\bheart\b",
            r"\bno (heart|cardiac) (disease|problem|issue)\b",
            r"\bcardiac (disease|condition|problem)\b",
        ]
        return any(re.search(p, msg_lower) for p in diagnosis_patterns)

    def check_diagnosis(self, msg, actual):
        msg_lower = msg.lower()
        predicted_disease = any(w in msg_lower for w in [
            "heart disease", "cardiac disease", "positive", "abnormal",
            "suffer from heart", "have heart", "diagnosed with heart",
            "cardiac condition"
        ])
        predicted_normal = any(w in msg_lower for w in [
            "normal", "no heart disease", "no cardiac", "healthy",
            "no disease", "clear", "negative"
        ])

        if predicted_disease and actual == "Heart Disease":
            return True
        if predicted_normal and actual == "Normal":
            return True
        return False