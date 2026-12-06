
import os
import re

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .database import get_connection, init_db
from .extractor import extract_actions


app = FastAPI(title="MeetMind AI API", version="0.3.0")


origins = [
    x.strip()
    for x in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000"
    ).split(",")
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.on_event("startup")
def startup():
    init_db()


def serialize_item(row):
    return {
        "id": row["id"],
        "action": row["action"],
        "owner": row["owner"],
        "deadline": row["deadline"],
        "confidence": row["confidence"],
        "commitment_type": row["commitment_type"],
        "evidence": {
            "quote": row["evidence_quote"],
            "speaker": row["evidence_speaker"],
            "verified": True
        },
        "status": row["status"]
    }


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "app": "MeetMind AI"
    }


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

@app.get("/api/dashboard")
def dashboard():

    with get_connection() as conn:

        meetings = conn.execute(
            "SELECT COUNT(*) FROM meetings"
        ).fetchone()[0]

        actions = conn.execute(
            "SELECT COUNT(*) FROM action_items"
        ).fetchone()[0]

        review = conn.execute(
            "SELECT COUNT(*) FROM action_items WHERE status='needs_review'"
        ).fetchone()[0]

        approved = conn.execute(
            "SELECT COUNT(*) FROM action_items WHERE status='approved'"
        ).fetchone()[0]

        recent = conn.execute("""
            SELECT m.id, m.title, m.created_at,
                   COUNT(a.id) AS item_count
            FROM meetings m
            LEFT JOIN action_items a ON a.meeting_id=m.id
            GROUP BY m.id
            ORDER BY m.id DESC
            LIMIT 5
        """).fetchall()

    return {
        "meetings": meetings,
        "actions": actions,
        "needs_review": review,
        "approved": approved,
        "recent_meetings": [dict(x) for x in recent]
    }


# --------------------------------------------------
# ACTION ITEMS
# --------------------------------------------------

@app.get("/api/action-items")
def action_items(status: str | None = None):

    query = """
        SELECT a.*, m.title AS meeting_title
        FROM action_items a
        JOIN meetings m ON m.id=a.meeting_id
    """

    params = ()

    if status:
        query += " WHERE a.status=?"
        params = (status,)

    query += " ORDER BY a.id DESC"

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()

    return [
        {
            **serialize_item(row),
            "meeting_title": row["meeting_title"]
        }
        for row in rows
    ]


# --------------------------------------------------
# UPLOAD MEETING / DUPLICATE DETECTION
# --------------------------------------------------

@app.post("/api/meetings/upload")
async def upload_meeting(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".txt"):
        raise HTTPException(
            status_code=400,
            detail="This MVP accepts .txt transcript files only."
        )

    content = await file.read()

    if len(content) > 2_000_000:
        raise HTTPException(
            status_code=400,
            detail="File is too large. Maximum size is 2 MB."
        )

    try:
        transcript = content.decode("utf-8-sig").strip()

    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Please upload a UTF-8 encoded text file."
        )

    if len(transcript) < 20:
        raise HTTPException(
            status_code=400,
            detail="Transcript is too short."
        )

    first_line = next(
        (
            x.strip()
            for x in transcript.splitlines()
            if x.strip()
        ),
        "Untitled meeting"
    )

    title = re.sub(
        r"^(meeting|title)\s*:\s*",
        "",
        first_line,
        flags=re.I
    )[:120]

    with get_connection() as conn:

        # Check for an exact duplicate transcript.
        existing = conn.execute(
            """
            SELECT id, title, created_at
            FROM meetings
            WHERE transcript = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (transcript,)
        ).fetchone()

        if existing:

            meeting_id = existing["id"]

            existing_items = conn.execute(
                """
                SELECT *
                FROM action_items
                WHERE meeting_id=?
                ORDER BY id
                """,
                (meeting_id,)
            ).fetchall()

            items = [
                serialize_item(row)
                for row in existing_items
            ]

            return {
                "meeting_id": meeting_id,
                "title": existing["title"],
                "transcript": transcript,
                "items": items,
                "duplicate": True,
                "extraction_mode": "demo-rule-based",
                "message": (
                    "This transcript has already been processed. "
                    "The existing meeting was returned instead "
                    "of creating a duplicate."
                )
            }

        # Extract commitments from a new transcript.
        extracted = [
            item
            for item in extract_actions(transcript)
            if item["evidence"]["quote"] in transcript
        ]

        # Save the meeting.
        cur = conn.execute(
            """
            INSERT INTO meetings (title, transcript)
            VALUES (?, ?)
            """,
            (title, transcript)
        )

        meeting_id = cur.lastrowid

        # Save its action items.
        for item in extracted:

            conn.execute(
                """
                INSERT INTO action_items
                (
                    meeting_id,
                    action,
                    owner,
                    deadline,
                    confidence,
                    commitment_type,
                    evidence_quote,
                    evidence_speaker,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    meeting_id,
                    item["action"],
                    item["owner"],
                    item["deadline"],
                    item["confidence"],
                    item["commitment_type"],
                    item["evidence"]["quote"],
                    item["evidence"]["speaker"],
                    item["status"]
                )
            )

        conn.commit()

    return {
        "meeting_id": meeting_id,
        "title": title,
        "transcript": transcript,
        "items": extracted,
        "duplicate": False,
        "extraction_mode": "demo-rule-based",
        "message": (
            f"Found {len(extracted)} explicit commitment(s)."
        )
    }


# --------------------------------------------------
# MEETING LIBRARY
# --------------------------------------------------

@app.get("/api/meetings")
def list_meetings():

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT m.id, m.title, m.created_at,
                   COUNT(a.id) AS item_count
            FROM meetings m
            LEFT JOIN action_items a ON a.meeting_id=m.id
            GROUP BY m.id
            ORDER BY m.id DESC
        """).fetchall()

    return [dict(x) for x in rows]


# --------------------------------------------------
# GET INDIVIDUAL MEETING
# --------------------------------------------------

@app.get("/api/meetings/{meeting_id}")
def get_meeting(meeting_id: int):

    with get_connection() as conn:

        # Corrected SQL query.
        meeting = conn.execute(
            "SELECT * FROM meetings WHERE id=?",
            (meeting_id,)
        ).fetchone()

        if not meeting:
            raise HTTPException(
                status_code=404,
                detail="Meeting not found."
            )

        rows = conn.execute(
            """
            SELECT *
            FROM action_items
            WHERE meeting_id=?
            ORDER BY id
            """,
            (meeting_id,)
        ).fetchall()

    return {
        "id": meeting["id"],
        "title": meeting["title"],
        "transcript": meeting["transcript"],
        "created_at": meeting["created_at"],
        "items": [
            serialize_item(x)
            for x in rows
        ]
    }


# --------------------------------------------------
# DELETE MEETING
# --------------------------------------------------

@app.delete("/api/meetings/{meeting_id}")
def delete_meeting(meeting_id: int):

    with get_connection() as conn:

        meeting = conn.execute(
            "SELECT id FROM meetings WHERE id=?",
            (meeting_id,)
        ).fetchone()

        if not meeting:
            raise HTTPException(
                status_code=404,
                detail="Meeting not found."
            )

        # Delete associated action items first.
        conn.execute(
            "DELETE FROM action_items WHERE meeting_id=?",
            (meeting_id,)
        )

        # Delete the meeting.
        conn.execute(
            "DELETE FROM meetings WHERE id=?",
            (meeting_id,)
        )

        conn.commit()

    return {
        "message": (
            "Meeting and its associated action items "
            "deleted successfully."
        ),
        "deleted_meeting_id": meeting_id
    }


# --------------------------------------------------
# HUMAN REVIEW
# --------------------------------------------------

class ReviewBody(BaseModel):
    status: str
    action: str | None = None
    owner: str | None = None
    deadline: str | None = None


@app.patch("/api/action-items/{item_id}")
def review_item(item_id: int, body: ReviewBody):

    if body.status not in {
        "approved",
        "rejected",
        "needs_review"
    }:
        raise HTTPException(
            status_code=400,
            detail="Invalid review status."
        )

    with get_connection() as conn:

        old = conn.execute(
            "SELECT * FROM action_items WHERE id=?",
            (item_id,)
        ).fetchone()

        if not old:
            raise HTTPException(
                status_code=404,
                detail="Action item not found."
            )

        conn.execute(
            """
            UPDATE action_items
            SET status=?, action=?, owner=?, deadline=?
            WHERE id=?
            """,
            (
                body.status,
                body.action if body.action is not None else old["action"],
                body.owner if body.owner is not None else old["owner"],
                body.deadline if body.deadline is not None else old["deadline"],
                item_id
            )
        )

        conn.commit()

        updated = conn.execute(
            "SELECT * FROM action_items WHERE id=?",
            (item_id,)
        ).fetchone()

    return serialize_item(updated)


# --------------------------------------------------
# EVALUATION
# --------------------------------------------------

class EvalItem(BaseModel):
    action: str


class EvaluationRequest(BaseModel):
    ground_truth: list[EvalItem]
    predictions: list[EvalItem]


@app.post("/api/evaluate")
def evaluate(body: EvaluationRequest):

    def norm(s):
        return re.sub(
            r"[^a-z0-9]+",
            " ",
            s.lower()
        ).strip()

    remaining = [
        norm(x.action)
        for x in body.ground_truth
    ]

    tp = fp = 0

    for prediction in [
        norm(x.action)
        for x in body.predictions
    ]:

        idx = next(
            (
                i
                for i, target in enumerate(remaining)
                if prediction and (
                    prediction == target
                    or prediction in target
                    or target in prediction
                )
            ),
            None
        )

        if idx is None:
            fp += 1
        else:
            tp += 1
            remaining.pop(idx)

    fn = len(remaining)

    precision = (
        tp / (tp + fp)
        if tp + fp
        else 0.0
    )

    recall = (
        tp / (tp + fn)
        if tp + fn
        else 0.0
    )

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall
        else 0.0
    )

    return {
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "note": (
            "Baseline normalized-text matching; validate annotations "
            "and matching policy before reporting benchmark results."
        )
    }
