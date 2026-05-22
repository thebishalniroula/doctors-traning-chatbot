# doctors-traning-chatbot

## Overview

This project involves developing a chatbot that uses natural language processing and machine learning to
provide automated responses to doctor’s queries. The chatbot should specifically be designed to train the
medical students with available diseases. You are free to choose any of the disease, for example, skin
cancer, heart disease, gastritis, etc.

The chatbot should act as a patient with specific medical condition and doctors should be able to get all
the symptoms of that specific disease by chatting with the chatbot.

---

# 🛠️ Setup & Installation

## 1. Prerequisites

Make sure you have the following installed:

- Node.js (v18 or later recommended)
- npm (comes with Node.js)
- Python (v3.9 or later)

---

## 2. Clone the Repository

```bash
git clone <your-repo-url>
cd doctors-training-chatbot
```

## 3. Setup virtual environement for backend (pthon/flask)

```bash
cd apps/backend

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate   # Mac/Linux
# venv\Scripts\activate    # Windows
```

## 4. Install dependencies

Go back to the root of the project:

```
cd ../../
```

And then run the installation script from the project root:

```bash
npm run setup
```

## 5 Running the Project

```bash
npm run dev
```

## Services

Frontend (Next.js)
`http://localhost:3000`
Backend API (Flask)
`http://localhost:5000`
