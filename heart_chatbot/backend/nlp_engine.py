import random
import re


class NLPEngine:
    def __init__(self, metadata):
        self.metadata = metadata

    # ------------------------------------------------------------------ #
    #  Opening                                                             #
    # ------------------------------------------------------------------ #

    def generate_patient_opening(self, patient_data):
        age = patient_data["age"]
        cp  = patient_data["chest_pain_label"]
        name = patient_data.get("name", "")
        intro = f"My name is {name}, I'm {age} years old" if name else f"I'm {age} years old"

        openings = {
            "Typical Angina": [
                f"Good morning, Doctor. {intro}. I've been having this squeezing chest pain that comes on when I exert myself -climbing stairs, walking uphill. My wife insisted I come in.",
                f"Hello Doctor. {intro}. I keep getting this tight pressure in my chest during physical activity. It goes away when I rest, but it's been happening more often lately.",
            ],
            "Atypical Angina": [
                f"Hi Doctor, {intro}. I've been having some chest discomfort -more of a burning or pressure feeling. It doesn't always happen during exercise, which confused me.",
                f"Hello. {intro}. I've had some strange chest sensations lately -not classic pain, more of an ache or tightness. Comes and goes unpredictably.",
            ],
            "Non-anginal Pain": [
                f"Good day Doctor. {intro}. I've been getting chest pain that doesn't seem linked to exercise -sometimes it's worse when I press on my chest or breathe deeply.",
                f"Hi, {intro}. My GP sent me here because I've had chest discomfort that comes and goes randomly. It's more of a sharp, stabbing sensation.",
            ],
            "Asymptomatic": [
                f"Hello Doctor, {intro}. I came in for a general check-up -no major complaints, but I have a family history of heart problems so I want to be cautious.",
                f"Hi. {intro}. I feel mostly fine honestly, just a bit more tired than usual. My doctor suggested a cardiac check given my age.",
            ],
        }
        return random.choice(openings.get(cp, [f"Hello Doctor. {intro}. I've been having some symptoms I'd like to discuss."]))

    # ------------------------------------------------------------------ #
    #  Main response dispatcher                                            #
    # ------------------------------------------------------------------ #

    def generate_response(self, doctor_msg, patient_data, history, **kwargs):
        msg_lower = doctor_msg.lower().strip()

        # Diagnosis check is always first
        if self.is_diagnosis_statement(doctor_msg):
            return self._respond_to_diagnosis(
                doctor_msg, patient_data,
                correct=kwargs.get("correct", False),
                explanation=kwargs.get("explanation"),
            )

        # Try every question-aware matcher in priority order
        for matcher in self._matchers():
            result = matcher(msg_lower, patient_data, history)
            if result:
                return result

        return self._respond_fallback(patient_data, history)

    # ------------------------------------------------------------------ #
    #  Matchers -ordered list, first match wins                          #
    # ------------------------------------------------------------------ #

    def _matchers(self):
        return [
            # Chest pain -specific questions first
            self._match_radiation,
            self._match_symptom_onset,
            self._match_pain_duration,
            self._match_pain_severity,
            self._match_pain_breathing,
            self._match_pain_trigger,
            self._match_pain_description,
            # Exercise
            self._match_walk_distance,
            self._match_breathless_exercise,
            self._match_reduced_activity,
            self._match_pain_rest_relief,
            # Blood pressure
            self._match_bp_home_monitor,
            self._match_bp_medication,
            self._match_bp_headache,
            self._match_bp_duration,
            # Cholesterol
            self._match_cholesterol_medication,
            self._match_cholesterol_diet,
            self._match_cholesterol_hdl_ldl,
            self._match_cholesterol_last_test,
            # Blood sugar
            self._match_diabetes_diagnosed,
            self._match_diabetes_medication,
            self._match_blood_sugar_check,
            self._match_blood_sugar_diet,
            # Heart rate
            self._match_palpitations,
            self._match_stress_test,
            self._match_palpitations_rest,
            self._match_irregular_hr,
            # ECG
            self._match_ecg_when,
            self._match_ecg_cardiologist,
            self._match_echocardiogram,
            self._match_ecg_explained,
            # Family
            self._match_family_age,
            self._match_family_siblings,
            self._match_family_diabetes,
            self._match_family_genetic,
            # Medication
            self._match_medication_side_effects,
            self._match_aspirin_blood_thinners,
            self._match_supplements,
            self._match_medication_adherence,
            # Smoking / lifestyle
            self._match_smoking_quantity,
            self._match_smoking_cessation,
            self._match_alcohol,
            self._match_exercise_general,
            # General symptoms
            self._match_swelling,
            self._match_dizziness,
            self._match_fainting,
            self._match_orthopnoea,
            # Acknowledgements
            self._match_acknowledgement,
            # Broad topic fallbacks (catch-all per topic)
            self._match_broad_chest_pain,
            self._match_broad_bp,
            self._match_broad_cholesterol,
            self._match_broad_blood_sugar,
            self._match_broad_heart_rate,
            self._match_broad_ecg,
            self._match_broad_family,
            self._match_broad_medication,
            self._match_broad_smoking,
            self._match_broad_wellbeing,
        ]

    # ------------------------------------------------------------------ #
    #  Helpers                                                             #
    # ------------------------------------------------------------------ #

    def _has(self, msg, *words):
        return any(w in msg for w in words)

    def _pick(self, lst):
        return random.choice(lst)

    # ================================================================== #
    #  CHEST PAIN                                                          #
    # ================================================================== #

    def _match_radiation(self, msg, p, h):
        if self._has(msg, "spread", "radiat", "arm", "jaw", "back", "shoulder", "neck"):
            cp = p["chest_pain_label"]
            if cp == "Typical Angina":
                return self._pick([
                    "Yes, sometimes the tightness spreads into my left arm and jaw. It's quite alarming when it does.",
                    "Occasionally it radiates down my left arm. My jaw has felt heavy a couple of times too.",
                ])
            elif cp == "Atypical Angina":
                return self._pick([
                    "Not really to my arm or jaw -it mostly stays in the centre of my chest.",
                    "Sometimes I feel it in my upper back, but not typically in my arm or jaw.",
                ])
            else:
                return self._pick([
                    "No, the pain stays localised to my chest. Doesn't go to my arm or jaw.",
                    "It doesn't spread anywhere -it's quite localised actually.",
                ])
        return None

    def _match_symptom_onset(self, msg, p, h):
        """How long have you BEEN HAVING this -weeks/months, not episode length."""
        if self._has(msg, "how long have you been", "how long have you had",
                     "when did this start", "when did it start", "how long has this been",
                     "how long ago did", "been feeling this way", "been experiencing",
                     "started having", "first notice", "first started"):
            cp = p["chest_pain_label"]
            if cp == "Typical Angina":
                return self._pick([
                    "It's been going on for about 3 months now. At first it was very occasional but it's become more frequent.",
                    "Around 2 to 3 months. It started mild and I ignored it, but it's been happening more regularly lately.",
                ])
            elif cp == "Atypical Angina":
                return self._pick([
                    "I've been noticing it for maybe 6 weeks or so. It's been quite inconsistent which is why I waited before coming in.",
                    "About 2 months. It comes and goes -some weeks are fine, others it happens several times.",
                ])
            elif cp == "Non-anginal Pain":
                return self._pick([
                    "On and off for a few months. It's not constant but it keeps coming back which worried me.",
                    "I'd say about 4 to 6 weeks of it being noticeable. Before that maybe occasional twinges I dismissed.",
                ])
            else:
                return self._pick([
                    "No specific symptom to pinpoint really. I've just been feeling a bit off for a couple of months -more tired than usual.",
                    "I don't have a clear onset. I've felt generally fine, just a bit more fatigued over the past few months.",
                ])
        return None

    def _match_pain_duration(self, msg, p, h):
        if self._has(msg, "how long does each", "how long does the pain", "how long does it last",
                     "how long each episode", "episode last", "each episode",
                     "duration of each", "how long does an attack", "minutes does it last"):
            cp = p["chest_pain_label"]
            if cp == "Typical Angina":
                return self._pick([
                    "Each episode usually lasts 2 to 5 minutes, then fades when I rest.",
                    "It comes on for a few minutes during exertion. Once I stop and rest it settles fairly quickly.",
                ])
            elif cp == "Atypical Angina":
                return self._pick([
                    "Each episode can last anywhere from a few minutes to half an hour. Quite unpredictable.",
                    "Sometimes it's brief -a minute or two. Other times it lingers for 20 minutes or so.",
                ])
            else:
                return self._pick([
                    "It can go on for quite a while -sometimes an hour or more. It's more of a persistent ache.",
                    "The pain can last a long time, sometimes all day as a dull background discomfort.",
                ])
        return None

    def _match_pain_severity(self, msg, p, h):
        if self._has(msg, "severe", "scale", "1 to 10", "1-10", "rate the pain", "how bad", "how intense", "out of 10"):
            cp = p["chest_pain_label"]
            scores = {
                "Typical Angina":  ("7 out of 10", "quite distressing"),
                "Atypical Angina": ("4 or 5 out of 10", "uncomfortable but manageable"),
                "Non-anginal Pain":("5 or 6 out of 10", "noticeable but I can still function"),
                "Asymptomatic":    ("2 out of 10 at most", "very mild, hardly worth mentioning"),
            }
            score, desc = scores.get(cp, ("4 out of 10", "moderate"))
            return f"I'd say about {score} -{desc}."
        return None

    def _match_pain_breathing(self, msg, p, h):
        if self._has(msg, "breath", "inhale", "breathe deeply", "deep breath", "inspiration", "worse when you breathe"):
            cp = p["chest_pain_label"]
            if cp == "Non-anginal Pain":
                return self._pick([
                    "Yes, actually -taking a deep breath does make it worse. That's one of the things that worried me.",
                    "It's definitely worse when I breathe deeply or when I press on my chest.",
                ])
            else:
                return self._pick([
                    "No, breathing deeply doesn't really change it. The pain comes on with activity, not breathing.",
                    "I haven't noticed breathing making it worse, no.",
                ])
        return None

    def _match_pain_trigger(self, msg, p, h):
        if self._has(msg, "trigger", "what causes", "bring it on", "what starts", "provoke", "makes it worse", "cause the pain"):
            cp = p["chest_pain_label"]
            if cp == "Typical Angina":
                return self._pick([
                    "Physical exertion is the main trigger -stairs, walking uphill, carrying shopping. Sometimes stress too.",
                    "It always comes on when I push myself physically. A brisk walk or climbing stairs is enough to set it off.",
                ])
            elif cp == "Atypical Angina":
                return self._pick([
                    "I'm not entirely sure -it doesn't always follow exercise. Sometimes it comes on after a meal, or randomly at rest.",
                    "It's hard to pinpoint. Sometimes exercise, sometimes completely at rest. No clear pattern.",
                ])
            elif cp == "Non-anginal Pain":
                return self._pick([
                    "It happens randomly -no clear trigger. Sometimes pressing on my chest or twisting my torso makes it flare.",
                    "Often after eating, or if I've been anxious. Exercise doesn't seem to trigger it though.",
                ])
            else:
                return self._pick([
                    "I don't really have a trigger -I get very occasional mild discomfort but nothing predictable.",
                    "Nothing specific triggers it. It's very mild and infrequent.",
                ])
        return None

    def _match_pain_description(self, msg, p, h):
        if self._has(msg, "describe", "what does the pain", "feel like", "character", "type of pain", "kind of pain", "nature of"):
            return self._respond_chest_pain_detail(p)
        return None

    def _match_broad_chest_pain(self, msg, p, h):
        if self._has(msg, "chest pain", "chest discomfort", "chest pressure", "chest tightness", "angina", "chest ache",
                     "tell me about your chest", "pain in your chest"):
            return self._respond_chest_pain_detail(p)
        return None

    def _respond_chest_pain_detail(self, p):
        cp = p["chest_pain_label"]
        responses = {
            "Typical Angina": [
                "It's a squeezing, pressure-like sensation right in the centre of my chest. Comes on during exertion and eases with rest.",
                "A tightening feeling -like someone is squeezing my chest. Mostly with physical activity.",
            ],
            "Atypical Angina": [
                "It's more of a burning or aching sensation -not the classic crushing chest pain you read about. It doesn't always follow exertion.",
                "Pressure and burning, mostly. Doesn't quite match what I expected heart pain to feel like.",
            ],
            "Non-anginal Pain": [
                "Sharp, stabbing pain that's quite localised. It gets worse when I press on my chest or take a deep breath.",
                "More of a stabbing or catching pain. Seems worse after eating or when I'm stressed.",
            ],
            "Asymptomatic": [
                "Honestly, I don't have significant chest pain. Just the occasional very mild discomfort, nothing alarming.",
                "No real chest pain to speak of. I'm more here for prevention given my family history.",
            ],
        }
        return self._pick(responses.get(cp, ["Some chest discomfort that comes and goes."]))

    # ================================================================== #
    #  EXERCISE                                                            #
    # ================================================================== #

    def _match_walk_distance(self, msg, p, h):
        if self._has(msg, "how far", "distance", "walk before", "how much can you walk", "far can you"):
            ea = p["exercise_angina_label"]
            if ea == "Yes":
                return self._pick([
                    "I can barely manage one flight of stairs before the chest discomfort starts. Walking on the flat I can do maybe 5 minutes.",
                    "About half a block on a flat surface before I feel it. I've had to stop and rest in embarrassing places.",
                ])
            else:
                return self._pick([
                    "I can walk 20 to 30 minutes on the flat without any chest pain. I do get a bit breathless if I push it.",
                    "A good 20 minutes at a steady pace. Hills are harder but I still manage without chest pain.",
                ])
        return None

    def _match_breathless_exercise(self, msg, p, h):
        if self._has(msg, "short of breath", "breathless", "out of breath", "breathing during exercise", "puffed"):
            ea = p["exercise_angina_label"]
            if ea == "Yes":
                return "Yes, I get quite breathless too -the chest pain and breathlessness often come together during exercise."
            else:
                return self._pick([
                    "A bit breathless if I really push myself, but nothing alarming. No chest pain with it.",
                    "Some breathlessness at high intensity, but my chest doesn't hurt. I just slow down.",
                ])
        return None

    def _match_reduced_activity(self, msg, p, h):
        if self._has(msg, "stopped exercising", "reduced activity", "avoid", "given up exercise", "changed your exercise", "cut back"):
            ea = p["exercise_angina_label"]
            if ea == "Yes":
                return self._pick([
                    "Yes, I've significantly cut back. I used to go for long walks but now I avoid anything that brings on the pain.",
                    "I've basically stopped exercising. Even daily tasks like gardening bring on the chest discomfort now.",
                ])
            else:
                return "I'm still reasonably active. I walk most days and haven't had to cut back significantly."
        return None

    def _match_pain_rest_relief(self, msg, p, h):
        if self._has(msg, "goes away when you rest", "relief when you rest", "stop and rest", "when you rest", "settle when", "ease when"):
            ea = p["exercise_angina_label"]
            cp = p["chest_pain_label"]
            if cp == "Typical Angina":
                return "Yes, it relieves quite quickly -usually within 2 to 3 minutes of stopping and resting."
            elif ea == "Yes":
                return "It does ease off when I rest, but it can take 5 to 10 minutes to fully settle."
            else:
                return "I don't really get exercise-related chest pain, so rest isn't really a factor for me."
        return None

    # ================================================================== #
    #  BLOOD PRESSURE                                                      #
    # ================================================================== #

    def _match_bp_home_monitor(self, msg, p, h):
        if self._has(msg, "monitor at home", "check at home", "own machine", "own monitor", "home blood pressure"):
            bp = p["resting_bp_s"]
            if bp > 140:
                return f"Yes, I have a monitor at home. My readings are typically around {bp} systolic -I know it's high."
            else:
                return f"I do monitor it occasionally. It's usually around {bp} systolic which I'm told is acceptable."
        return None

    def _match_bp_medication(self, msg, p, h):
        if self._has(msg, "blood pressure medication", "bp medication", "antihypertensive", "prescribed for blood pressure", "tablets for blood pressure"):
            bp = p["resting_bp_s"]
            if bp > 140:
                return self._pick([
                    "Yes, I'm on amlodipine. Though my readings are still a bit high even on medication.",
                    "I was prescribed ramipril a few months ago. I don't always remember to take it consistently.",
                ])
            else:
                return "No, I'm not on any blood pressure medication. My levels have been acceptable so far."
        return None

    def _match_bp_headache(self, msg, p, h):
        if self._has(msg, "headache", "lightheaded", "light headed", "light-headed"):
            bp = p["resting_bp_s"]
            if bp > 140:
                return "Yes, I do get headaches -especially in the morning. And occasionally lightheaded standing up quickly."
            else:
                return "No, not really. The occasional headache but nothing I'd link to blood pressure."
        return None

    def _match_bp_duration(self, msg, p, h):
        if self._has(msg, "how long have you had", "blood pressure issue", "hypertension for", "when did your blood pressure"):
            bp = p["resting_bp_s"]
            if bp > 140:
                return self._pick([
                    "About 3 or 4 years now. It was picked up at a routine check and has been borderline or high since.",
                    "My GP first mentioned it a couple of years ago. It's been gradually creeping up.",
                ])
            else:
                return "It's always been fairly normal. No long-standing issues."
        return None

    def _match_broad_bp(self, msg, p, h):
        if self._has(msg, "blood pressure", "systolic", "hypertension", "mmhg"):
            bp = p["resting_bp_s"]
            if bp > 140:
                return f"My blood pressure has been running high -around {bp} systolic. I'm aware it needs better control."
            elif bp > 120:
                return f"It's been borderline elevated -around {bp} systolic. I've been watching my salt intake."
            else:
                return f"It's been fairly normal -around {bp} systolic last time I checked."
        return None

    # ================================================================== #
    #  CHOLESTEROL                                                         #
    # ================================================================== #

    def _match_cholesterol_medication(self, msg, p, h):
        if self._has(msg, "cholesterol medication", "statin", "cholesterol-lowering", "cholesterol drug", "medication for cholesterol"):
            chol = p["cholesterol"]
            if chol > 240:
                return self._pick([
                    "My GP mentioned starting me on a statin but I haven't begun it yet. I wanted a specialist opinion first.",
                    "I was prescribed atorvastatin a few weeks ago but haven't collected it from the pharmacy yet.",
                ])
            elif chol > 200:
                return "Not yet -my GP said we'd try diet and lifestyle first and retest in 3 months."
            else:
                return "No medication needed -my levels have been within normal range."
        return None

    def _match_cholesterol_diet(self, msg, p, h):
        if self._has(msg, "dietary changes", "diet for cholesterol", "eating habits", "changed your diet", "what you eat for cholesterol"):
            chol = p["cholesterol"]
            if chol > 200:
                return self._pick([
                    "I've been trying to cut back on saturated fat -less red meat, more fish. Though I'm not always consistent.",
                    "I've made some changes -less fried food, more vegetables. Hard to keep it up though.",
                ])
            else:
                return "I try to eat reasonably well -not perfect, but I watch my fat intake and eat plenty of vegetables."
        return None

    def _match_cholesterol_hdl_ldl(self, msg, p, h):
        if self._has(msg, "hdl", "ldl", "good cholesterol", "bad cholesterol", "breakdown", "separately"):
            return self._pick([
                "I don't remember the HDL and LDL breakdown specifically. My GP just said the total was high.",
                "I was given the total figure but not the breakdown. I should probably ask for that.",
            ])
        return None

    def _match_cholesterol_last_test(self, msg, p, h):
        if self._has(msg, "last cholesterol", "when was your cholesterol", "recently checked cholesterol", "last lipid"):
            chol = p["cholesterol"]
            if chol == 0:
                return "It's been quite a while -probably over a year. I know I should have it checked."
            else:
                return f"About 3 or 4 months ago. The reading was {chol} mg/dl."
        return None

    def _match_broad_cholesterol(self, msg, p, h):
        if self._has(msg, "cholesterol", "lipid"):
            chol = p["cholesterol"]
            if chol == 0:
                return "I haven't had my cholesterol measured recently -it's been a while."
            elif chol > 240:
                return f"My cholesterol was {chol} mg/dl a few months ago. My GP said it was quite high."
            elif chol > 200:
                return f"Borderline high -around {chol} mg/dl. I've been trying to adjust my diet."
            else:
                return f"Within normal range -around {chol} mg/dl from my last test."
        return None

    # ================================================================== #
    #  BLOOD SUGAR                                                         #
    # ================================================================== #

    def _match_diabetes_diagnosed(self, msg, p, h):
        if self._has(msg, "diagnosed with diabetes", "formally diagnosed", "do you have diabetes", "are you diabetic", "have diabetes"):
            fbs = p["fasting_blood_sugar_label"]
            if fbs == "True (> 120 mg/dl)":
                return self._pick([
                    "Not formally diagnosed, but my fasting levels are borderline. My GP is monitoring me for prediabetes.",
                    "I've been told I'm prediabetic -my fasting blood sugar is consistently above 120.",
                ])
            else:
                return "No, I've not been diagnosed with diabetes. My blood sugar has been normal."
        return None

    def _match_diabetes_medication(self, msg, p, h):
        if self._has(msg, "diabetes medication", "metformin", "insulin", "medication for sugar", "medication for blood sugar"):
            fbs = p["fasting_blood_sugar_label"]
            if fbs == "True (> 120 mg/dl)":
                return self._pick([
                    "Not yet -my doctor said we'd try lifestyle changes first before starting metformin.",
                    "I was just started on a low dose of metformin last month.",
                ])
            else:
                return "No, I'm not on any diabetes medication. My blood sugar is normal."
        return None

    def _match_blood_sugar_check(self, msg, p, h):
        if self._has(msg, "check your blood sugar", "monitor your glucose", "test your sugar", "check your sugar", "glucose at home"):
            fbs = p["fasting_blood_sugar_label"]
            if fbs == "True (> 120 mg/dl)":
                return "Yes, I check it at home about twice a week. It's consistently been above 120."
            else:
                return "Not regularly -I get it checked at annual blood tests and it's always been normal."
        return None

    def _match_blood_sugar_diet(self, msg, p, h):
        if self._has(msg, "diet for blood sugar", "diet for diabetes", "low sugar diet", "low carb", "sugar in your diet"):
            fbs = p["fasting_blood_sugar_label"]
            if fbs == "True (> 120 mg/dl)":
                return "I've been trying to cut down on white bread and sugary drinks. It's a work in progress."
            else:
                return "I don't follow any specific diet for blood sugar -it's been normal so I haven't needed to."
        return None

    def _match_broad_blood_sugar(self, msg, p, h):
        if self._has(msg, "blood sugar", "glucose", "diabetes", "fasting", "sugar level"):
            fbs = p["fasting_blood_sugar_label"]
            if fbs == "True (> 120 mg/dl)":
                return "My fasting blood sugar has been elevated -above 120 mg/dl. I'm being monitored for prediabetes."
            else:
                return "My fasting blood sugar is normal -below 120 mg/dl. No concerns raised by my doctor."
        return None

    # ================================================================== #
    #  HEART RATE                                                          #
    # ================================================================== #

    def _match_palpitations(self, msg, p, h):
        if self._has(msg, "racing", "pounding", "palpitation", "heart beat fast", "flutter", "skipping", "heart beating fast"):
            ea = p["exercise_angina_label"]
            if ea == "Yes":
                return self._pick([
                    "Yes, I get a racing sensation during exertion -alongside the chest pain. It's quite unpleasant.",
                    "My heart does pound quite hard when the chest pain comes on during exercise.",
                ])
            else:
                return self._pick([
                    "Occasionally I feel my heart beating fast, but it settles quickly and I don't get chest pain with it.",
                    "Very rarely. Maybe a brief flutter now and then but nothing sustained.",
                ])
        return None

    def _match_stress_test(self, msg, p, h):
        if self._has(msg, "stress test", "treadmill test", "exercise test", "exercise tolerance test", "etт"):
            hr = p["max_heart_rate"]
            return f"Yes, I've had a stress test. My maximum heart rate reached {hr} beats per minute. I'm not sure what that means in terms of my fitness."
        return None

    def _match_palpitations_rest(self, msg, p, h):
        if self._has(msg, "palpitations at rest", "when sitting", "when lying", "resting palpitation", "at rest palpitation"):
            return self._pick([
                "Occasionally when I'm lying in bed I notice my heart. But it's nothing that keeps me awake regularly.",
                "Now and then, yes. Usually settles after a minute or so.",
            ])
        return None

    def _match_irregular_hr(self, msg, p, h):
        if self._has(msg, "irregular", "rhythm", "skipped beat", "missed beat", "arrhythmia", "uneven heartbeat", "heart feel irregular"):
            ecg = p["resting_ecg_label"]
            if ecg != "Normal":
                return self._pick([
                    "The doctor who did my ECG mentioned something about my rhythm but didn't fully explain it to me.",
                    "Occasionally I feel like my heart pauses or skips -it's very brief but unsettling.",
                ])
            else:
                return "Not that I've noticed. My previous ECG was apparently normal."
        return None

    def _match_broad_heart_rate(self, msg, p, h):
        if self._has(msg, "heart rate", "pulse", "beats per minute", "bpm", "resting heart", "max heart"):
            hr = p["max_heart_rate"]
            return f"During my stress test, my heart rate got up to about {hr} beats per minute. At rest I'm usually in the 70s I think."
        return None

    # ================================================================== #
    #  ECG                                                                 #
    # ================================================================== #

    def _match_ecg_when(self, msg, p, h):
        if self._has(msg, "when was your last ecg", "when did you have an ecg", "last heart tracing", "last ecg done"):
            return self._pick([
                "About 6 months ago at my last GP appointment.",
                "A year ago I think -when I first mentioned the chest symptoms.",
            ])
        return None

    def _match_ecg_cardiologist(self, msg, p, h):
        if self._has(msg, "cardiologist", "referred to a specialist", "sent to a specialist", "specialist after ecg"):
            ecg = p["resting_ecg_label"]
            if ecg != "Normal":
                return "My GP mentioned referring me after the ECG result but I've been waiting -which is partly why I'm here."
            else:
                return "No referral -the ECG was normal so my GP just said to monitor things."
        return None

    def _match_echocardiogram(self, msg, p, h):
        if self._has(msg, "echocardiogram", "echo", "ultrasound of the heart", "heart scan", "cardiac ultrasound"):
            return self._pick([
                "No, I haven't had an echocardiogram. Would that be useful in my case?",
                "Not yet. I wasn't aware that was an option -my GP just did the standard ECG.",
            ])
        return None

    def _match_ecg_explained(self, msg, p, h):
        if self._has(msg, "explain the ecg", "what did they say about", "what did the ecg mean", "ecg result mean", "told you about your ecg"):
            ecg = p["resting_ecg_label"]
            if ecg == "Normal":
                return "They said it was normal -nothing to worry about. That was reassuring at the time."
            elif ecg == "Abnormality in ST-T wave":
                return "The doctor mentioned some ST-T wave changes but didn't explain what that meant. I've been meaning to ask."
            else:
                return "They said something about left ventricular changes. I didn't fully understand it and wished I'd asked more questions."
        return None

    def _match_broad_ecg(self, msg, p, h):
        if self._has(msg, "ecg", "ekg", "electrocardiogram", "heart tracing", "heart rhythm", "heart test"):
            ecg = p["resting_ecg_label"]
            responses = {
                "Normal": "I had an ECG about a year ago and they said it was normal.",
                "Abnormality in ST-T wave": "My ECG showed some ST-T wave changes -the doctor flagged it but didn't explain fully.",
                "Left ventricular hypertrophy": "I was told my ECG showed left ventricular changes. I was put on a monitoring plan.",
            }
            return responses.get(ecg, "I've had ECGs done but I'm not entirely sure of the results.")
        return None

    # ================================================================== #
    #  FAMILY HISTORY                                                      #
    # ================================================================== #

    def _match_family_age(self, msg, p, h):
        if self._has(msg, "what age did", "how old was", "age did your family", "when did your family member"):
            return self._pick([
                "My father had his heart attack at 62. He survived but it changed everything for the family.",
                "My mother's hypertension was picked up in her late 50s. My brother had a cardiac event at 58.",
            ])
        return None

    def _match_family_siblings(self, msg, p, h):
        if self._has(msg, "sibling", "brother", "sister", "other family member", "any of your siblings"):
            return self._pick([
                "My older brother had some kind of heart rhythm problem diagnosed last year.",
                "No siblings with heart disease -just my father on the paternal side.",
            ])
        return None

    def _match_family_diabetes(self, msg, p, h):
        if self._has(msg, "diabetes in the family", "family history of diabetes", "family diabetes", "diabetes also run"):
            return self._pick([
                "Yes, my mother has type 2 diabetes -picked up in her 60s.",
                "Not as far as I know. Heart disease runs in the family but not diabetes specifically.",
            ])
        return None

    def _match_family_genetic(self, msg, p, h):
        if self._has(msg, "genetic", "cardiovascular risk assessment", "inherited risk", "hereditary risk", "genetic test"):
            return self._pick([
                "I haven't had a formal genetic risk assessment. My GP just noted the family history.",
                "No -is that something you'd recommend given my family background?",
            ])
        return None

    def _match_broad_family(self, msg, p, h):
        if self._has(msg, "family history", "family member", "hereditary", "runs in the family", "father", "mother", "parent"):
            return self._pick([
                "My father had a heart attack in his early 60s. That's a big part of why I'm here.",
                "There's definitely heart disease on my father's side. My mother has hypertension.",
                "No major heart problems in my immediate family that I know of.",
            ])
        return None

    # ================================================================== #
    #  MEDICATION                                                          #
    # ================================================================== #

    def _match_medication_side_effects(self, msg, p, h):
        if self._has(msg, "side effect", "adverse", "reaction to medication", "problem with your medication", "tolerate the medication"):
            return self._pick([
                "The amlodipine gave me some ankle swelling at first, but it settled down.",
                "No major issues. I've tolerated everything well so far.",
                "The statin made my muscles ache a bit -my GP halved the dose and it's better now.",
            ])
        return None

    def _match_aspirin_blood_thinners(self, msg, p, h):
        if self._has(msg, "aspirin", "blood thinner", "anticoagulant", "warfarin", "clopidogrel", "rivaroxaban", "do you take aspirin"):
            return self._pick([
                "I take low-dose aspirin daily -my GP started me on it a couple of years ago.",
                "No, I'm not on aspirin or blood thinners at the moment.",
            ])
        return None

    def _match_supplements(self, msg, p, h):
        if self._has(msg, "supplement", "vitamin", "omega", "fish oil", "herbal", "over the counter", "over-the-counter"):
            return self._pick([
                "I take vitamin D and fish oil. I read they might help with heart health.",
                "Just a multivitamin. Nothing specific for my heart.",
                "No supplements -I try to get everything from my diet.",
            ])
        return None

    def _match_medication_adherence(self, msg, p, h):
        if self._has(msg, "miss doses", "forget to take", "take it every day", "consistent with medication", "do you ever miss"):
            return self._pick([
                "I try to be consistent but I'll be honest -I miss doses occasionally, maybe once or twice a week.",
                "Pretty good actually. I keep my tablets by my toothbrush so I remember.",
            ])
        return None

    def _match_broad_medication(self, msg, p, h):
        if self._has(msg, "medication", "medicine", "drug", "tablet", "pill", "prescription", "currently taking", "taking any"):
            return self._pick([
                "I'm on amlodipine for blood pressure and a statin for cholesterol.",
                "Just low-dose aspirin for now. My doctor may add more depending on today's results.",
                "No cardiac medications at the moment. Just a daily multivitamin.",
            ])
        return None

    # ================================================================== #
    #  SMOKING / LIFESTYLE                                                 #
    # ================================================================== #

    def _match_smoking_quantity(self, msg, p, h):
        if self._has(msg, "how many cigarettes", "how much did you smoke", "cigarettes per day", "packets per day", "pack a day"):
            return self._pick([
                "About 15 a day when I was smoking. A pack could last me a day and a half.",
                "I was a light smoker -5 or 6 cigarettes a day at most.",
            ])
        return None

    def _match_smoking_cessation(self, msg, p, h):
        if self._has(msg, "how long ago did you quit", "when did you stop smoking", "nicotine replacement", "patches", "quit smoking"):
            return self._pick([
                "I quit 5 years ago. Used nicotine patches for the first month -really helped.",
                "I gave up 8 years ago cold turkey. Hardest thing I've ever done.",
                "I've tried to quit twice. Currently I'm down to a few a week but haven't fully stopped.",
            ])
        return None

    def _match_alcohol(self, msg, p, h):
        if self._has(msg, "alcohol", "drink alcohol", "wine", "beer", "units of alcohol", "drinking"):
            return self._pick([
                "I drink socially -maybe a glass of wine a few times a week. Nothing excessive.",
                "I don't drink much -the occasional beer at the weekend.",
                "I've cut back on alcohol recently. Maybe 5 or 6 units a week.",
            ])
        return None

    def _match_exercise_general(self, msg, p, h):
        if self._has(msg, "exercise regularly", "how active", "do you exercise", "regular exercise", "go to the gym", "play sport"):
            ea = p["exercise_angina_label"]
            if ea == "Yes":
                return "I've been avoiding exercise because of the chest pain. I used to walk daily but I'm scared to push myself now."
            else:
                return self._pick([
                    "I walk about 30 minutes most days. I try to stay active but I'm not a gym person.",
                    "Fairly active -I cycle at weekends and walk to work when the weather allows.",
                ])
        return None

    def _match_broad_smoking(self, msg, p, h):
        if self._has(msg, "smok", "cigarette", "tobacco"):
            return self._pick([
                "I smoked for about 15 years but quit 5 years ago.",
                "I've never smoked. Never saw the appeal.",
                "I'm an occasional social smoker -a few cigarettes a week at most.",
            ])
        return None

    # ================================================================== #
    #  GENERAL SYMPTOMS                                                    #
    # ================================================================== #

    def _match_swelling(self, msg, p, h):
        if self._has(msg, "swelling", "swollen", "ankle", "swollen legs", "oedema", "edema", "puffy feet", "puffy legs"):
            return self._pick([
                "Some mild ankle swelling at the end of the day, yes. I thought it was from standing at work.",
                "I haven't noticed any significant swelling in my legs or ankles.",
            ])
        return None

    def _match_dizziness(self, msg, p, h):
        if self._has(msg, "dizzy", "dizziness", "lightheaded", "light-headed", "vertigo", "spinning", "feeling faint"):
            bp = p["resting_bp_s"]
            if bp > 140:
                return "Yes, I get lightheaded sometimes -especially when I stand up quickly. I suspect it's the blood pressure."
            else:
                return "Occasionally lightheaded but nothing severe. Usually if I haven't eaten properly."
        return None

    def _match_fainting(self, msg, p, h):
        if self._has(msg, "faint", "blackout", "pass out", "loss of consciousness", "collapse", "syncope", "ever fainted"):
            return self._pick([
                "I've never actually fainted, but I've had a few moments where I felt like I might.",
                "No, I've never fainted. Just the occasional near-miss feeling.",
            ])
        return None

    def _match_orthopnoea(self, msg, p, h):
        if self._has(msg, "wake at night", "night breathlessness", "breathless at night", "sleep breathless", "number of pillows", "orthopnoea", "paroxysmal"):
            return self._pick([
                "I sleep flat and I'm fine. I haven't woken up breathless in the night.",
                "Once or twice I've woken up feeling a bit breathless, but it settled quickly. I assumed I'd been lying awkwardly.",
            ])
        return None

    # ================================================================== #
    #  ACKNOWLEDGEMENTS                                                    #
    # ================================================================== #

    def _match_acknowledgement(self, msg, p, h):
        if self._has(msg, "thank you", "thanks", "okay", "ok", "alright", "understood", "i see", "got it", "noted", "i understand"):
            return self._pick([
                "Of course, Doctor. Please ask if there's anything else you'd like to know.",
                "Understood. I'm happy to answer any other questions you have.",
                "Sure. Is there anything specific you'd like me to elaborate on?",
            ])
        return None

    # ================================================================== #
    #  BROAD WELLBEING                                                     #
    # ================================================================== #

    def _match_broad_wellbeing(self, msg, p, h):
        if self._has(msg, "how are you", "how do you feel", "feeling today", "how have you been", "energy level", "tired", "fatigue", "overall health", "in general"):
            cp = p["chest_pain_label"]
            if cp == "Asymptomatic":
                return "I feel reasonably well honestly. A bit more tired than usual but nothing I'd call alarming."
            else:
                return self._pick([
                    "Not my best, Doctor. The symptoms have been worrying me and it's affecting my sleep a bit.",
                    "Managing day-to-day but I've been anxious about these symptoms. Good to finally be seen.",
                ])
        return None

    # ================================================================== #
    #  FALLBACK                                                            #
    # ================================================================== #

    def _respond_fallback(self, p, history):
        return self._pick([
            "Could you explain what you mean by that? I want to make sure I'm giving you the right information.",
            "I'm not entirely sure I understand the question, Doctor. Could you rephrase it?",
            f"I'm {p['age']} years old and I've been experiencing these symptoms for a few weeks. Is there something specific you'd like to know?",
            "I'll do my best to answer -could you be a little more specific?",
        ])

    # ================================================================== #
    #  DIAGNOSIS                                                           #
    # ================================================================== #

    def _respond_to_diagnosis(self, msg, p, correct=False, explanation=None):
        if correct and explanation:
            return self._respond_correct_diagnosis(p, explanation)
        return self._respond_wrong_diagnosis()

    def _respond_correct_diagnosis(self, p, explanation):
        disease_type = explanation.get("disease_type", "heart disease")
        risk_factors = explanation.get("risk_factors", [])

        symptoms_mentioned = []
        for rf in risk_factors:
            flag  = rf.get("flag", "")
            label = rf.get("label", "")
            if flag in ("high", "medium"):
                if "Chest Pain"       in label: symptoms_mentioned.append("the chest pain I described")
                elif "ST"            in label: symptoms_mentioned.append("the irregular heart tracing")
                elif "Exercise"      in label: symptoms_mentioned.append("the pain during exercise")
                elif "Cholesterol"   in label: symptoms_mentioned.append("my elevated cholesterol")
                elif "Blood Pressure" in label: symptoms_mentioned.append("my high blood pressure")

        seen = set(); unique = []
        for s in symptoms_mentioned:
            if s not in seen: seen.add(s); unique.append(s)
        symptoms_mentioned = unique[:3]

        if   len(symptoms_mentioned) == 0: symptom_str = ""
        elif len(symptoms_mentioned) == 1: symptom_str = symptoms_mentioned[0]
        elif len(symptoms_mentioned) == 2: symptom_str = symptoms_mentioned[0] + " and " + symptoms_mentioned[1]
        else: symptom_str = ", ".join(symptoms_mentioned[:-1]) + ", and " + symptoms_mentioned[-1]

        is_normal = "Heart Disease" not in (explanation.get("actual") or "")
        sym_normal  = ("Knowing that " + symptom_str + " are within normal limits is reassuring. ") if symptom_str else ""
        sym_worried = (symptom_str if symptom_str else "these symptoms")
        sym_knew    = ("I knew " + symptom_str + " wasn't normal. ") if symptom_str else ""
        sym_cap     = (symptom_str.capitalize() + " had been worrying me. ") if symptom_str else ""
        if is_normal:
            options = [
                f"I'm relieved to hear that, Doctor. {sym_normal}What should I do to keep my heart healthy going forward?",
                f"That's good to know. I was worried about {sym_worried}, but I'm glad there's no significant cardiac disease.",
            ]
        else:
            options = [
                f"I had a feeling something was wrong, Doctor. {sym_cap}So it is {disease_type}? What does that mean for my treatment?",
                f"Thank you for being honest with me. {sym_knew}A diagnosis of {disease_type} is frightening. Can it be managed?",
            ]
        return self._pick(options)

    def _respond_wrong_diagnosis(self):
        return self._pick([
            "I see... I'm not sure I fully understand. Could you explain what you found and why you came to that conclusion?",
            "Okay Doctor, if you're certain. But my symptoms have been quite significant -are you confident in that assessment?",
            "I'll trust your judgement, Doctor. Though some of what I've described seems worrying to me. What makes you sure?",
        ])

    def is_diagnosis_statement(self, msg):
        msg_lower = msg.lower()
        patterns = [
            r"\bdiagnos(e|is|ed)\b",
            r"\bsuffer(ing)? from\b",
            r"\byou have\b",
            r"\bmy (assessment|conclusion|diagnosis)\b",
            r"\bheart disease\b",
            r"\bnormal\b.*\bheart\b",
            r"\bno (heart|cardiac) (disease|problem|issue)\b",
            r"\bcardiac (disease|condition|problem)\b",
            r"\bpatient is (normal|healthy|clear|fine)\b",
            r"\b(all )?clear\b",
            r"\bno significant\b",
            r"\bhealthy heart\b",
            r"\bno disease\b",
        ]
        return any(re.search(pat, msg_lower) for pat in patterns)

    def check_diagnosis(self, msg, actual):
        msg_lower = msg.lower()
        predicted_disease = any(w in msg_lower for w in [
            "heart disease", "cardiac disease", "positive", "abnormal",
            "suffer from heart", "have heart", "diagnosed with heart", "cardiac condition",
        ])
        predicted_normal = any(w in msg_lower for w in [
            "normal", "no heart disease", "no cardiac", "healthy",
            "no disease", "clear", "negative",
        ])
        if predicted_disease and actual == "Heart Disease": return True
        if predicted_normal  and actual == "Normal":        return True
        return False

    # ================================================================== #
    #  SUGGESTED QUESTIONS                                                 #
    # ================================================================== #

    def get_suggested_questions(self, last_doctor_msg, patient_data, history):
        msg_lower = (last_doctor_msg or "").lower()
        covered   = self._get_covered_topics(history)

        topic_followups = {
            "chest_pain":  [
                "Does the pain spread to your arm, jaw or back?",
                "How long does each episode of chest pain last?",
                "On a scale of 1-10, how severe is the pain?",
                "Does the pain get worse when you breathe deeply?",
            ],
            "exercise": [
                "How far can you walk before the discomfort starts?",
                "Do you get short of breath during exercise?",
                "Does the pain go away quickly when you rest?",
                "Have you had to reduce your physical activity recently?",
            ],
            "bp": [
                "Do you monitor your blood pressure at home?",
                "Have you been prescribed blood pressure medication?",
                "Do you get headaches or dizziness?",
                "How long have you had blood pressure issues?",
            ],
            "cholesterol": [
                "Are you on any cholesterol medication?",
                "Have you made dietary changes for your cholesterol?",
                "Do you know your HDL and LDL levels separately?",
                "When was your last cholesterol blood test?",
            ],
            "blood_sugar": [
                "Have you been formally diagnosed with diabetes?",
                "Are you on any diabetes medication?",
                "Do you check your blood sugar regularly at home?",
                "Do you follow a special diet for your blood sugar?",
            ],
            "heart_rate": [
                "Do you ever feel your heart racing or pounding?",
                "Have you had a formal stress test before?",
                "Do you experience palpitations when sitting at rest?",
                "Does your heart rate feel irregular or uneven?",
            ],
            "ecg": [
                "When was your last ECG done?",
                "Were you referred to a cardiologist after the ECG?",
                "Have you ever had an echocardiogram or heart scan?",
                "Did the doctor explain what your ECG result meant?",
            ],
            "family": [
                "At what age did your family member have heart problems?",
                "Do any of your siblings have heart disease?",
                "Does diabetes also run in your family?",
                "Have you had a genetic cardiovascular risk assessment?",
            ],
            "medication": [
                "Have you had any side effects from your heart medications?",
                "Do you take aspirin or any blood thinners regularly?",
                "Are you taking any over-the-counter supplements?",
                "Do you ever miss doses of your medication?",
            ],
            "smoking": [
                "How many cigarettes did you smoke per day?",
                "How long ago did you quit smoking?",
                "Do you drink alcohol regularly?",
                "Do you exercise regularly?",
            ],
        }

        current_topic = self._detect_topic(msg_lower)
        suggestions   = []

        if current_topic and current_topic in topic_followups:
            suggestions = list(topic_followups[current_topic])

        uncovered_topics = [t for t in topic_followups if t not in covered and t != current_topic]
        uncovered_qs     = self._get_uncovered_questions(uncovered_topics, patient_data)

        result = suggestions[:2] + uncovered_qs
        result = result[:4]

        defaults = [
            "Can you describe how you have been feeling overall?",
            "Have you had any recent hospital visits or tests?",
            "Do you have any allergies to medications?",
            "Is there anything else you think I should know?",
        ]
        while len(result) < 4:
            for d in defaults:
                if d not in result:
                    result.append(d)
                    break

        return result[:4]

    def _detect_topic(self, msg_lower):
        if self._has(msg_lower, "chest pain", "chest discomfort", "chest pressure", "chest tightness", "angina"): return "chest_pain"
        if self._has(msg_lower, "exercise", "walk", "exertion", "stairs", "physical activity"):                   return "exercise"
        if self._has(msg_lower, "blood pressure", "systolic", "hypertension"):                                    return "bp"
        if self._has(msg_lower, "cholesterol", "lipid", "ldl", "hdl"):                                            return "cholesterol"
        if self._has(msg_lower, "blood sugar", "glucose", "diabetes", "fasting"):                                 return "blood_sugar"
        if self._has(msg_lower, "heart rate", "pulse", "palpitation", "beats per minute"):                        return "heart_rate"
        if self._has(msg_lower, "ecg", "ekg", "electrocardiogram", "heart tracing"):                              return "ecg"
        if self._has(msg_lower, "family history", "family member", "hereditary", "father", "mother"):             return "family"
        if self._has(msg_lower, "medication", "medicine", "drug", "tablet", "pill"):                              return "medication"
        if self._has(msg_lower, "smok", "cigarette", "tobacco"):                                                  return "smoking"
        return None

    def _get_covered_topics(self, history):
        covered = set()
        for msg in history:
            if msg["role"] == "doctor":
                topic = self._detect_topic(msg["content"].lower())
                if topic:
                    covered.add(topic)
        return covered

    def _get_uncovered_questions(self, uncovered_topics, patient_data):
        order = ["chest_pain","exercise","bp","cholesterol","blood_sugar","heart_rate","ecg","family","medication","smoking"]
        first_qs = {
            "chest_pain":  "Can you describe your chest pain or discomfort?",
            "exercise":    "Do you experience any pain or discomfort during exercise?",
            "bp":          "What has your blood pressure been like recently?",
            "cholesterol": "Have you had your cholesterol levels checked recently?",
            "blood_sugar": "What is your fasting blood sugar level?",
            "heart_rate":  "Do you ever feel your heart racing or pounding?",
            "ecg":         "Have you had an ECG or heart tracing done before?",
            "family":      "Is there any family history of heart disease?",
            "medication":  "Are you currently taking any medications?",
            "smoking":     "Do you smoke or have you smoked in the past?",
        }
        return [first_qs[t] for t in order if t in uncovered_topics]