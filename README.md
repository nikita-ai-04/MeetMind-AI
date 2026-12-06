# MeetMind AI — Meeting Intelligence Platform

**From conversations to accountable execution.**

MeetMind AI is a meeting intelligence platform that transforms meeting transcripts into structured, actionable information. It identifies commitments, extracts action items, assigns owners, detects deadlines, and provides supporting transcript evidence.

The platform also includes confidence-driven human review, allowing users to approve or reject extracted action items before treating them as confirmed tasks.

## Key Features

- **Transcript Upload:** Upload `.txt` meeting transcripts (maximum 2 MB).
- **Action Item Extraction:** Identify explicit and supported implicit commitments.
- **Owner Identification:** Associate extracted commitments with their speakers.
- **Deadline Detection:** Identify supported weekday deadlines.
- **Evidence-Based Extraction:** Preserve exact transcript excerpts supporting extracted actions.
- **Confidence Scoring:** Assign heuristic confidence scores to extracted items.
- **Human-in-the-Loop Review:** Approve or reject extracted action items.
- **Meeting Management:** View meetings and delete unwanted records.
- **Dashboard:** Monitor meetings, action items, review status, and basic analytics.
- **Benchmark Evaluation:** Calculate precision, recall, and F1 score against manually defined expected results.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Next.js, React, TypeScript |
| Styling | CSS |
| Backend | Python, FastAPI |
| Database | SQLite |
| Extraction Engine | Python Regex and Rule-Based NLP |
| Validation | Exact Transcript Evidence Matching |
| API Documentation | Swagger / OpenAPI |

## Project Architecture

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

## Requirements

- Python 3.10+
- Node.js 20+
- npm

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/nikita-ai-04/Dejavu-AI.git
cd MeetMind-AI
```

### 2. Set up the backend

Open a terminal:

```powershell
cd backend
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Start the backend:

```powershell
uvicorn app.main:app --reload
```

Backend: http://localhost:8000

API documentation: http://localhost:8000/docs

### 3. Set up the frontend

Open a second terminal from the project root:

```powershell
cd frontend
npm install
Copy-Item .env.local.example .env.local
npm run dev
```

Frontend: http://localhost:3000

### 4. Test the application

1. Open the frontend in your browser.
2. Upload `sample_transcript.txt`.
3. Review the extracted action items.
4. Inspect their transcript evidence and confidence scores.
5. Approve or reject items through the review workflow.

## Benchmark Evaluation

MeetMind AI includes a small benchmark suite to evaluate its extraction performance.

The benchmark currently covers:

- Explicit commitment extraction.
- Implicit commitment extraction.
- False-positive filtering.

### Run the benchmark

From the main project directory:

```powershell
python benchmarks/run_benchmark.py
```

### Initial benchmark results

| Metric | Result |
|---|---:|
| True Positives | 4 |
| False Positives | 0 |
| False Negatives | 0 |
| Precision | 100% |
| Recall | 100% |
| F1 Score | 100% |
| Evidence Verified | 100% |

**Benchmark scope:** These results were obtained using three manually written test transcripts containing four expected action items. They demonstrate performance on the current test cases only and should not be interpreted as general real-world accuracy.

Evidence verification currently checks whether the extracted evidence quote exists in the original transcript. It does not independently establish that every extracted commitment is semantically correct.

## Current Limitations

MeetMind AI is a functional local MVP and is not yet production-ready.

Current limitations include:

- Extraction uses rule-based patterns rather than a fully integrated LLM.
- Implicit commitment detection supports selected linguistic patterns.
- Confidence scores are heuristic and are not calibrated probabilities.
- Only `.txt` transcript uploads are supported.
- Audio and video transcription are not implemented.
- PDF and DOCX parsing are not implemented.
- Advanced speaker diarization is not implemented.
- Supabase authentication and cloud persistence are not integrated.
- Benchmark coverage is currently small and requires expansion.
- Production deployment and scalability improvements remain future work.

## Future Improvements

- Integrate an LLM for more robust commitment extraction.
- Improve implicit commitment detection.
- Support audio and video meeting transcription.
- Add PDF and DOCX transcript support.
- Integrate Supabase authentication and cloud storage.
- Expand benchmark datasets and evaluate extraction quality across diverse meetings.
- Introduce team collaboration and notifications.
- Improve analytics and reporting.

## Project Objective

The goal of MeetMind AI is to bridge the gap between meeting conversations and accountable execution by transforming unstructured discussions into structured, evidence-supported action items.

---

**MeetMind AI — From conversations to accountable execution.**