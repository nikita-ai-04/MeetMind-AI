# MeetMind AI

### From conversations to accountable execution.

**MeetMind AI** is a meeting intelligence platform designed to transform unstructured meeting transcripts into structured, actionable information.

It identifies explicit and supported implicit commitments, extracts action items, assigns owners, detects deadlines, and preserves supporting transcript evidence.

With a confidence-driven human review workflow, users can inspect, approve, or reject extracted action items before treating them as confirmed tasks.

---

## Overview

Meetings often contain important commitments that get lost in lengthy conversations and unstructured notes.

MeetMind AI addresses this problem by converting meeting transcripts into structured action items with identifiable owners, deadlines, confidence scores, and supporting evidence.

The goal is simple: **turn meeting conversations into accountable execution.**

## Key Features

| Feature | Description |
|---|---|
| Transcript Upload | Upload `.txt` meeting transcripts (maximum 2 MB) |
| Action Item Extraction | Identify explicit and supported implicit commitments |
| Owner Identification | Associate commitments with their respective speakers |
| Deadline Detection | Detect supported weekday deadlines |
| Evidence-Based Extraction | Preserve exact transcript excerpts supporting each action |
| Confidence Scoring | Assign heuristic confidence scores to extracted items |
| Human-in-the-Loop Review | Approve or reject extracted action items |
| Meeting Management | View and delete previously uploaded meetings |
| Analytics Dashboard | Monitor meetings, action items, review status, and basic analytics |
| Benchmark Evaluation | Measure precision, recall, and F1 score against manually defined expected results |

## Application Screenshots

### Dashboard
![MeetMind AI Dashboard](docs/screenshots/dashboard.png)

### Meetings
![Meetings](docs/screenshots/meetings.png)

### Action Items
![Action Items](docs/screenshots/action%20items.png)

### Analytics
![Analytics Dashboard](docs/screenshots/analytics.png)

### Review Queue
![Review Queue 1](docs/screenshots/review%20queue1.png)

![Review Queue 2](docs/screenshots/review%20queue2.png)

## System Architecture

MeetMind AI follows a frontend-backend architecture.

```mermaid
flowchart TD
    A[User] --> B[Next.js Frontend]
    B --> C[FastAPI Backend]
    C --> D[Rule-Based Extraction Engine]
    D --> E[Evidence Verification]
    E --> F[Confidence Scoring]
    F --> G[SQLite Database]
    G --> H[Action Items and Meeting Results]
    H --> B
    B --> I[Human Review]
    I --> J[Approve or Reject]
    J --> G
```

### Processing Workflow

1. The user uploads a meeting transcript.
2. The FastAPI backend receives and processes the transcript.
3. The extraction engine identifies explicit and supported implicit commitments.
4. Owners and supported deadlines are extracted.
5. Transcript evidence is checked against the original text.
6. Confidence scores are assigned to extracted action items.
7. Results are stored in SQLite.
8. Users review and approve or reject extracted items through the frontend.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Next.js, React, TypeScript |
| Styling | CSS |
| Backend | Python, FastAPI |
| Database | SQLite |
| Extraction Engine | Python Regex and Rule-Based NLP |
| Evidence Validation | Exact Transcript Evidence Matching |
| API Documentation | Swagger / OpenAPI |
| Benchmarking | Python |

## Project Structure

```text
MeetMind-AI/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── extractor.py
│   │   └── database.py
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── app/
│   ├── package.json
│   └── .env.local.example
│
├── benchmarks/
│   ├── test_cases.json
│   └── run_benchmark.py
│
├── sample_transcript.txt
├── README.md
└── .gitignore
```

## Getting Started

Follow these instructions to run MeetMind AI locally.

### Prerequisites

- Python 3.10 or higher
- Node.js 20 or higher
- npm
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/nikita-ai-04/MeetMind-AI.git
cd MeetMind-AI
```

### 2. Backend Setup

Navigate to the backend directory:

```powershell
cd backend
```

Create a Python virtual environment:

```powershell
python -m venv .venv
```

Activate the environment in Windows PowerShell:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Install the dependencies:

```powershell
pip install -r requirements.txt
```

Create the local environment file:

```powershell
Copy-Item .env.example .env
```

Start the backend server:

```powershell
uvicorn app.main:app --reload
```

Backend URL: http://localhost:8000

Interactive API documentation: http://localhost:8000/docs

### 3. Frontend Setup

Open a second terminal from the project root:

```powershell
cd frontend
```

Install dependencies:

```powershell
npm install
```

Create the local environment file:

```powershell
Copy-Item .env.local.example .env.local
```

Start the development server:

```powershell
npm run dev
```

Frontend URL: http://localhost:3000

### 4. Test the Application

1. Open the frontend in your browser.
2. Upload `sample_transcript.txt`.
3. Review the extracted action items.
4. Inspect supporting transcript evidence and confidence scores.
5. Approve or reject items through the human review workflow.

## Benchmark Evaluation

MeetMind AI includes a small benchmark suite to evaluate action item extraction against manually defined expected results.

### Current Test Coverage

- Explicit commitment extraction.
- Implicit commitment extraction.
- False-positive filtering.

### Running the Benchmark

From the main project directory:

```powershell
python benchmarks/run_benchmark.py
```

### Initial Benchmark Results

| Metric | Result |
|---|---:|
| True Positives (TP) | 4 |
| False Positives (FP) | 0 |
| False Negatives (FN) | 0 |
| Precision | 100% |
| Recall | 100% |
| F1 Score | 100% |
| Evidence Verified | 100% |

**Important — Benchmark Scope**

These initial results were obtained using three manually written test transcripts containing four expected action items.

They demonstrate performance on the current test cases only and should not be interpreted as general real-world accuracy.

Evidence verification currently checks whether an extracted evidence quote exists in the original transcript. It does not independently establish the semantic correctness of every extracted commitment.

## Current Limitations

MeetMind AI is a functional local MVP and is not yet production-ready.

Current limitations include:

- Extraction relies on rule-based patterns rather than a fully integrated LLM.
- Implicit commitment detection supports selected linguistic patterns.
- Confidence scores are heuristic and are not calibrated probabilities.
- Only `.txt` transcript uploads are supported.
- Audio and video transcription are not implemented.
- PDF and DOCX parsing are not implemented.
- Advanced speaker diarization is not implemented.
- Supabase authentication and cloud persistence are not integrated.
- Benchmark coverage is currently limited and requires expansion.
- Production deployment and scalability improvements remain future work.

## Future Improvements

- Integrate an LLM for more robust commitment extraction.
- Improve implicit commitment detection and contextual understanding.
- Support audio and video meeting transcription.
- Add PDF and DOCX transcript support.
- Integrate Supabase authentication and cloud storage.
- Expand benchmark datasets and evaluate performance across diverse meeting scenarios.
- Introduce team collaboration and notifications.
- Improve analytics and reporting.

## Project Objective

The objective of MeetMind AI is to bridge the gap between meeting conversations and accountable execution.

By transforming unstructured discussions into structured, evidence-supported action items, the platform aims to make meeting outcomes easier to track, review, and execute.

---

**MeetMind AI — From conversations to accountable execution.**