# AI Resume Analyzer & Mock Interview Platform

A full-stack application that helps job seekers prepare in two concrete ways: it scores a resume against a real job description using a deterministic ATS engine, and it runs voice-enabled mock interviews with an AI interviewer that asks follow-up questions based on your actual weak spots. A built-in planner keeps interview dates and prep goals in one place.

Everything runs on a local, self-hosted AI stack — there is no dependency on OpenAI, Anthropic, or any paid API. The tradeoff, discussed honestly further down, is that local inference on a CPU is slow.

---

## Table of contents

- [What this project does](#what-this-project-does)
- [Screenshots](#screenshots)
- [Tech stack](#tech-stack)
- [Project structure](#project-structure)
- [How the ATS scoring actually works](#how-the-ats-scoring-actually-works)
- [Getting started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Backend setup](#backend-setup)
  - [Frontend setup](#frontend-setup)
- [Environment variables](#environment-variables)
- [API overview](#api-overview)
- [Running tests](#running-tests)
- [Performance notes (read this before you judge the wait times)](#performance-notes)
- [Known limitations](#known-limitations)
- [Possible next steps](#possible-next-steps)

---

## What this project does

**Resume Analyzer.** Upload a PDF or DOCX resume, paste in a job description, and get back a score out of 100 along with a full breakdown of where the points came from — keyword overlap, grammar, formatting, project depth, experience depth, education, action verb usage, and achievements. The score itself is calculated with fixed rules, not guessed by a language model. The AI is only brought in afterward, to explain the number in plain language and suggest specific improvements: rewritten bullet points, missing keywords, and general recommendations.

**Mock Interview.** Set a job title, your years of experience, a job description, a difficulty level, and how many questions you want. The AI asks one question at a time, evaluates your answer across several dimensions (technical accuracy, communication, confidence, relevance), and uses whatever you struggled with to steer the next question. At the end you get a full report: an overall score, a breakdown across six skill areas, your strong and weak topics, and a hiring-style recommendation. You can also do this by voice — speak your answer, it gets transcribed automatically, and the platform can read questions aloud so the whole thing feels closer to a real interview than a form.

**Planner.** A simple calendar for interview dates and personal prep goals, plus a todo list. Starting a mock interview can automatically add it to the calendar so you don't have to track dates in two places.

---

## Screenshots

*(Add screenshots here as you take them. Suggested shots: the login screen, the dashboard, a resume analysis result with the score breakdown chart, an active mock interview with the voice recording button, and the final interview report.)*

<!--
![Dashboard](./screenshots/dashboard.png)
![Resume Analysis](./screenshots/resume-analysis.png)
![Mock Interview](./screenshots/mock-interview.png)
![Final Report](./screenshots/final-report.png)
![Planner](./screenshots/planner.png)
-->

---

## Tech stack

**Backend**
- Python 3.12, FastAPI
- MongoDB via Motor (async driver), no ORM
- JWT authentication, bcrypt password hashing
- Ollama running a local LLM (currently `gemma3:4b`) for anything language-related
- PyMuPDF and python-docx for resume text extraction
- faster-whisper for speech-to-text, pyttsx3 for text-to-speech
- pytest and pytest-asyncio for testing

**Frontend**
- React (via Vite)
- Tailwind CSS, with a custom glassmorphism design system
- react-router-dom for routing
- axios for API calls, with automatic access-token refresh
- recharts for charts and score visualizations
- lucide-react for icons

**Deliberately not used:** Docker, Redis, Celery, RabbitMQ, Kubernetes, LangChain, LlamaIndex, or any ORM. The goal from the start was to keep the stack lightweight and easy to reason about, even if that meant writing a bit more code by hand.

---

## Project structure

```
clg_project/
├── backend/
│   ├── app/
│   │   ├── api/            → route handlers (auth, resume, interview, profile, planner)
│   │   ├── auth/            → JWT handling, password hashing, the get_current_user dependency
│   │   ├── services/        → business logic: AI client, resume parsing, ATS scoring,
│   │   │                       interview orchestration, voice, planner
│   │   ├── models/           → shape of each Mongo document
│   │   ├── schemas/          → Pydantic request/response models
│   │   ├── database/          → Mongo connection and repositories
│   │   ├── utils/              → file validation, text extraction, logging, response formatting
│   │   ├── prompts/             → every LLM prompt lives here as a .txt file, not hardcoded in Python
│   │   └── core/                 → settings and constants (including the ATS scoring weights)
│   ├── tests/
│   ├── main.py
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── pages/           → one file per route (Login, Dashboard, Resumes, Interviews, Planner, Todos, Settings...)
    │   ├── components/       → Sidebar, cards, modals, chart widgets
    │   ├── hooks/             → useAudioRecorder for the voice recording flow
    │   └── lib/                → the axios instance and its refresh-token interceptor
    └── tailwind.config.js
```

---

## How the ATS scoring actually works

This is worth explaining because it is the part of the project I am most deliberate about. Early on it would have been easy to just ask the language model "give this resume a score out of 100" — but that produces a number that changes between runs, cannot be explained with any precision, and is hard to trust. Instead, the score is computed the same way every time, from fixed weights:

| Category | Weight |
|---|---|
| Keyword match against the job description | 40% |
| Experience depth | 15% |
| Grammar | 10% |
| Formatting | 10% |
| Project depth | 10% |
| Education | 5% |
| Action verb usage | 5% |
| Achievements and certifications | 5% |

Grammar and formatting issues are detected by the language model first, since that genuinely needs language understanding, but the actual point deductions are arithmetic from there. Keyword matching checks both the resume's listed skills and its experience/project text against the job description, including full multi-word phrases like "machine learning" so a skill doesn't get missed just because a naive tokenizer would split it into two words.

Once the score is calculated, the model is asked a second time — but only to explain why the score landed where it did and to write qualitative feedback. It is explicitly told not to recalculate or contradict the numbers it is given.

---

## Getting started

### Prerequisites

- Python 3.12
- Node.js (for the frontend)
- MongoDB running locally, or a connection string to MongoDB Atlas
- [Ollama](https://ollama.com) installed, with a model pulled (this project currently uses `gemma3:4b`)
- ffmpeg on your PATH (needed by faster-whisper for audio decoding)

This was built and tested on Windows 11 with no GPU. It will work on other operating systems, but the exact shell commands below are PowerShell; adjust them if you are on macOS or Linux. Also worth knowing up front: pyttsx3, used for text-to-speech, relies on Windows' built-in SAPI5 voices. On Linux it falls back to a different engine (usually espeak) with noticeably lower voice quality, and on macOS it uses NSSpeechSynthesizer. If you're deploying this to a Linux server rather than running it locally, budget time to test or replace the TTS piece.

### Backend setup

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt --break-system-packages
```

Pull the model Ollama will use:

```powershell
ollama pull gemma3:4b
```

Copy `.env.example` to `.env` and fill in real values, especially `JWT_SECRET` and `MONGODB_URL`. Then start Ollama and the API:

```powershell
ollama serve
```

In a separate terminal:

```powershell
uvicorn main:app --reload
```

The API is now running at `http://127.0.0.1:8000`, with interactive docs at `http://127.0.0.1:8000/docs`.

### Frontend setup

```powershell
cd frontend
npm install
npm run dev
```

The app runs at `http://localhost:5173`. Make sure the backend's CORS settings include this origin (already configured in `main.py` for local development).

---

## Environment variables

Set these in `backend/.env`:

```
MONGODB_URL=
MONGODB_DB_NAME=

JWT_SECRET=
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=30
JWT_REFRESH_EXPIRE_DAYS=7

OLLAMA_URL=http://localhost:11434/api/generate
OLLAMA_MODEL=gemma3:4b

UPLOAD_FOLDER=uploads
MAX_UPLOAD_SIZE=5242880

WHISPER_MODEL_SIZE=base
WHISPER_DEVICE=cpu
WHISPER_COMPUTE_TYPE=int8
TTS_RATE=175
```

---

## API overview

All responses share one envelope shape: `{ success, message, data, errors, timestamp }`.

| Area | Endpoints |
|---|---|
| Auth | `POST /auth/register`, `POST /auth/login`, `POST /auth/refresh`, `GET /auth/me`, `PUT /auth/change-password` |
| Resume | `POST /resume/upload`, `POST /resume/analyze`, `GET /resume/history`, `GET /resume/{id}` |
| Interview | `POST /interview/start`, `POST /interview/answer`, `POST /interview/transcribe`, `POST /interview/speak`, `GET /interview/history`, `GET /interview/{id}` |
| Planner | `POST/GET /planner/events`, `PUT/DELETE /planner/events/{id}` |
| Todos | `POST/GET /todos`, `PUT/DELETE /todos/{id}` |
| Profile | `GET/PUT /profile` |

The full interactive documentation, generated automatically by FastAPI, is the more reliable reference — visit `/docs` while the server is running.

---

## Running tests

```powershell
pytest -m "not slow"
```

This runs the fast suite: authentication flow tests against a real MongoDB instance, and pure-Python unit tests for the ATS scoring logic. It does not touch Ollama and finishes in under thirty seconds.

Tests that exercise real AI calls (full resume analysis, a complete interview session) are intentionally kept as standalone scripts rather than part of the pytest suite, since each one can take several minutes on CPU-only hardware and would make routine test runs impractical.

---

## Performance notes

Worth being upfront about this: every AI-backed feature runs on a local model with no GPU acceleration, which means it is genuinely slow compared to what you'd get from a hosted API. A full resume analysis makes three sequential calls to the model (structure parsing, a grammar and formatting pass, then the explanation) and can take two to four minutes. A five-question mock interview, including the final report, can take ten to fifteen minutes. This is a deliberate tradeoff for running entirely offline and free of API costs, not a bug to be fixed — but it does mean the UI needs to set expectations properly, which is why loading states throughout the app say things like "this can take a couple of minutes" rather than showing a bare spinner.

---

## Known limitations

- There is no email-based password reset flow. Changing a password requires being logged in and knowing the current one.
- Uploaded resumes are stored on local disk, which will not persist if the backend is deployed somewhere with an ephemeral filesystem.
- There is no centralized request-logging middleware; individual services log their own timing.
- The planner's calendar view is a chronological list rather than a month grid.
- Test coverage for the resume and interview AI flows is manual rather than automated, for the performance reasons described above.

---

## Possible next steps

- Swap resume storage to an object store (S3 or similar) if this ever gets deployed somewhere without persistent disk
- Add a proper forgot-password flow with email verification
- Add a month-grid view to the planner
- Look at a faster or GPU-backed inference setup if this needs to feel responsive for more than one user at a time
- Add centralized logging middleware for every request, not just AI-timing logs
