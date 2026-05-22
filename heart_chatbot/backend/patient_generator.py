import random

MALE_FIRST = [
    "James", "Oliver", "William", "Henry", "George", "Arthur", "Charlie",
    "Liam", "Noah", "Ethan", "Michael", "Robert", "Thomas", "David", "Richard",
    "Samuel", "Daniel", "Joseph", "Benjamin", "Alexander"
]
FEMALE_FIRST = [
    "Emma", "Olivia", "Sophia", "Isabella", "Mia", "Charlotte", "Amelia",
    "Harper", "Evelyn", "Abigail", "Grace", "Hannah", "Emily", "Sarah",
    "Elizabeth", "Victoria", "Eleanor", "Catherine", "Margaret", "Dorothy"
]
LAST_NAMES = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
    "Davis", "Wilson", "Taylor", "Anderson", "Thomas", "Jackson", "White",
    "Harris", "Martin", "Thompson", "Patel", "Chen", "Wong", "Kim",
    "O'Brien", "Murphy", "Walsh", "Kennedy"
]


class PatientGenerator:
    def __init__(self, metadata):
        self.metadata = metadata

    def generate_patient(self):
        sex = random.choice([0, 1])
        first = random.choice(MALE_FIRST if sex == 1 else FEMALE_FIRST)
        last = random.choice(LAST_NAMES)
        name = f"{first} {last}"

        age = random.randint(30, 77)
        chest_pain_type = random.choice([1, 2, 3, 4])
        resting_bp_s = random.randint(94, 200)
        cholesterol = random.choice([0] * 2 + list(range(100, 400)))
        fasting_blood_sugar = random.choice([0, 0, 0, 1])
        resting_ecg = random.choice([0, 1, 2])
        max_heart_rate = random.randint(71, 202)
        exercise_angina = random.choice([0, 1])
        oldpeak = round(random.uniform(0, 6.2), 1)
        st_slope = random.choice([0, 1, 2, 3])

        return {
            "name": name,
            "age": age,
            "sex": sex,
            "sex_label": self.metadata["sex"][str(sex)],
            "chest_pain_type": chest_pain_type,
            "chest_pain_label": self.metadata["chest_pain_type"][str(chest_pain_type)],
            "resting_bp_s": resting_bp_s,
            "cholesterol": cholesterol,
            "fasting_blood_sugar": fasting_blood_sugar,
            "fasting_blood_sugar_label": self.metadata["fasting_blood_sugar"][str(fasting_blood_sugar)],
            "resting_ecg": resting_ecg,
            "resting_ecg_label": self.metadata["resting_ecg"][str(resting_ecg)],
            "max_heart_rate": max_heart_rate,
            "exercise_angina": exercise_angina,
            "exercise_angina_label": self.metadata["exercise_angina"][str(exercise_angina)],
            "oldpeak": oldpeak,
            "st_slope": st_slope,
            "st_slope_label": self.metadata["st_slope"][str(st_slope)],
        }

    def get_model_features(self, patient_data):
        return [
            patient_data["age"],
            patient_data["sex"],
            patient_data["chest_pain_type"],
            patient_data["resting_bp_s"],
            patient_data["cholesterol"],
            patient_data["fasting_blood_sugar"],
            patient_data["resting_ecg"],
            patient_data["max_heart_rate"],
            patient_data["exercise_angina"],
            patient_data["oldpeak"],
            patient_data["st_slope"],
        ]
