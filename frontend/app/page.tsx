"use client";

import { useEffect, useState } from "react";
import {
  Activity,
  ArrowUpRight,
  Check,
  CheckCircle2,
  ClipboardList,
  FileText,
  LayoutDashboard,
  ListChecks,
  Loader2,
  Search,
  ShieldCheck,
  UploadCloud,
  X,
  Trash2
} from "lucide-react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

type Item = {
  id?: number;
  action: string;
  owner?: string | null;
  deadline?: string | null;
  confidence: number;
  commitment_type: string;
  status: string;
  evidence: {
    quote: string;
    speaker?: string | null;
    verified: boolean;
  };
  meeting_title?: string;
};

type Dashboard = {
  meetings: number;
  actions: number;
  needs_review: number;
  approved: number;
  recent_meetings: {
    id: number;
    title: string;
    created_at: string;
    item_count: number;
  }[];
};

type MeetingRecord = Dashboard["recent_meetings"][number];

export default function Home() {
  const [dashboard, setDashboard] = useState<Dashboard>({
    meetings: 0,
    actions: 0,
    needs_review: 0,
    approved: 0,
    recent_meetings: []
  });

  const [items, setItems] = useState<Item[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [tab, setTab] = useState("Overview");
  const [search, setSearch] = useState("");

  const [deletingMeetingId, setDeletingMeetingId] = useState<number | null>(null);

  // --------------------------------------------------
  // REFRESH DASHBOARD DATA
  // --------------------------------------------------

  async function refresh() {
    try {
      const [d, a] = await Promise.all([
        fetch(`${API}/api/dashboard`),
        fetch(`${API}/api/action-items`)
      ]);

      if (!d.ok || !a.ok) {
        throw new Error("Cannot connect to backend. Start the FastAPI server first.");
      }

      setDashboard(await d.json());
      setItems(await a.json());
      setError("");

    } catch (e) {
      setError(
        e instanceof Error
          ? e.message
          : "Backend connection failed."
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    refresh();
  }, []);

  // --------------------------------------------------
  // UPLOAD TRANSCRIPT
  // --------------------------------------------------

  async function upload(file?: File) {
    if (!file) return;

    setError("");
    setMessage("");

    if (!file.name.toLowerCase().endsWith(".txt")) {
      setError("This MVP currently accepts .txt transcript files only.");
      return;
    }

    setUploading(true);

    const form = new FormData();
    form.append("file", file);

    try {
      const res = await fetch(`${API}/api/meetings/upload`, {
        method: "POST",
        body: form
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.detail || "Upload failed.");
      }

      setMessage(
        `${data.message} Exact evidence quotes were checked against the transcript.`
      );

      setTab("Action Items");
      await refresh();

    } catch (e) {
      setError(e instanceof Error ? e.message : "Upload failed.");
    } finally {
      setUploading(false);
    }
  }

  // --------------------------------------------------
  // REVIEW ACTION ITEMS
  // --------------------------------------------------

  async function review(
    item: Item,
    status: "approved" | "rejected"
  ) {
    if (!item.id) return;

    try {
      const res = await fetch(`${API}/api/action-items/${item.id}`, {
        method: "PATCH",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ status })
      });

      if (!res.ok) {
        throw new Error("Could not update action item.");
      }

      await refresh();

    } catch (e) {
      setError(
        e instanceof Error
          ? e.message
          : "Review update failed."
      );
    }
  }

  // --------------------------------------------------
  // DELETE MEETING
  // --------------------------------------------------

  async function deleteMeeting(meeting: MeetingRecord) {
    const confirmed = window.confirm(
      `Are you sure you want to delete "${meeting.title}"?\n\nThis will permanently delete the meeting and all its associated action items. This action cannot be undone.`
    );

    if (!confirmed) return;

    setError("");
    setMessage("");
    setDeletingMeetingId(meeting.id);

    try {
      const res = await fetch(
        `${API}/api/meetings/${meeting.id}`,
        {
          method: "DELETE"
        }
      );

      const data = await res.json();

      if (!res.ok) {
        throw new Error(
          data.detail || "Could not delete this meeting."
        );
      }

      setMessage(
        "Meeting and its associated action items were deleted successfully."
      );

      await refresh();

    } catch (e) {
      setError(
        e instanceof Error
          ? e.message
          : "Meeting deletion failed."
      );
    } finally {
      setDeletingMeetingId(null);
    }
  }

  // --------------------------------------------------
  // SEARCH
  // --------------------------------------------------

  const filtered = items.filter((x) =>
    `${x.action} ${x.owner || ""} ${x.meeting_title || ""}`
      .toLowerCase()
      .includes(search.toLowerCase())
  );

  // Put the least certain pending items first.
  const reviewQueueItems = filtered
    .filter((item) => item.status === "needs_review")
    .sort((a, b) => a.confidence - b.confidence);

  // --------------------------------------------------
  // MAIN INTERFACE
  // --------------------------------------------------

  return (
    <div className="shell">

      <aside className="sidebar">

        <div className="brand">
          <div className="brand-mark">M</div>
          <span>
            MeetMind <em>AI</em>
          </span>
        </div>

        <div className="nav-label">WORKSPACE</div>

        {[
          ["Overview", LayoutDashboard],
          ["Meetings", FileText],
          ["Action Items", ListChecks],
          ["Review Queue", ShieldCheck],
          ["Analytics", Activity]
        ].map(([name, Icon]: any) => (
          <button
            key={name}
            className={`nav ${tab === name ? "active" : ""}`}
            onClick={() => setTab(name)}
          >
            <Icon size={16} />
            {name}
          </button>
        ))}

        <div className="sidebar-bottom">
          <span className="status-dot" />
          Local demo environment
          <p>From conversations to accountable execution.</p>
        </div>

      </aside>

      <main className="main">

        <header className="topbar">
          <div>
            <div className="eyebrow">MEETING INTELLIGENCE</div>
            <div className="top-title">Workspace</div>
          </div>

          <div className="profile">MM</div>
        </header>

        <section className="page-heading">

          <div>
            <div className="eyebrow">
              YOUR WORKSPACE / {tab.toUpperCase()}
            </div>

            <h1>
              {tab === "Overview" ? "Good afternoon" : tab}
            </h1>

            <p className="subtitle">
              Turn meeting conversations into clear, accountable next steps.
            </p>
          </div>

          <label className="primary-button upload-button">
            <UploadCloud size={16} />
            Upload transcript

            <input
              hidden
              type="file"
              accept=".txt,text/plain"
              onChange={(e) => upload(e.target.files?.[0])}
            />
          </label>

        </section>

        {(error || message) && (
          <div className={`notice ${error ? "notice-error" : ""}`}>
            {error || message}

            <button
              onClick={() => {
                setError("");
                setMessage("");
              }}
            >
              <X size={14} />
            </button>
          </div>
        )}

        {/* OVERVIEW */}

        {tab === "Overview" && (
          <>

            <section className="stats-grid">

              <Stat
                label="Total meetings"
                value={dashboard.meetings}
                icon={<FileText size={17} />}
              />

              <Stat
                label="Action items"
                value={dashboard.actions}
                icon={<ClipboardList size={17} />}
              />

              <Stat
                label="Pending review"
                value={dashboard.needs_review}
                icon={<ShieldCheck size={17} />}
              />

              <Stat
                label="Approved"
                value={dashboard.approved}
                icon={<CheckCircle2 size={17} />}
              />

            </section>

            <section className="overview-grid">

              <div className="panel">

                <div className="panel-heading">
                  <div>
                    <h2>Recent meetings</h2>
                    <p>Latest transcripts processed</p>
                  </div>

                  <span className="soft-tag">All activity</span>
                </div>

                {loading ? (
                  <Loading />
                ) : dashboard.recent_meetings.length ? (
                  dashboard.recent_meetings.map((m) => (
                    <Meeting
                      key={m.id}
                      meeting={m}
                    />
                  ))
                ) : (
                  <Empty text="No meetings yet. Upload a transcript to get started." />
                )}

              </div>

              <div className="panel">

                <div className="panel-heading">
                  <div>
                    <h2>Analyze a meeting</h2>
                    <p>Start with a transcript file</p>
                  </div>
                </div>

                <label className="dropzone">

                  <div className="upload-symbol">
                    <UploadCloud size={22} />
                  </div>

                  <strong>
                    {uploading
                      ? "Analyzing transcript…"
                      : "Choose a transcript"}
                  </strong>

                  <span>TXT files · up to 2 MB</span>

                  <input
                    hidden
                    type="file"
                    accept=".txt,text/plain"
                    disabled={uploading}
                    onChange={(e) => upload(e.target.files?.[0])}
                  />

                </label>

                {uploading && (
                  <div className="uploading">
                    <Loader2 className="spin" size={14} />
                    Processing transcript
                  </div>
                )}

                <div className="helper">
                  <ShieldCheck size={14} />
                  Evidence quotes are checked against the uploaded text.
                </div>

              </div>

            </section>

            <section className="panel bottom-panel">

              <div className="panel-heading">
                <div>
                  <h2>Latest action items</h2>
                  <p>Commitments detected from your meetings</p>
                </div>

                <button
                  className="text-button"
                  onClick={() => setTab("Action Items")}
                >
                  View all <ArrowUpRight size={14} />
                </button>
              </div>

              <ItemsList
                items={filtered.slice(0, 3)}
                loading={loading}
                onReview={review}
              />

            </section>

          </>
        )}

        {/* ACTION ITEMS AND REVIEW QUEUE */}

        {(tab === "Action Items" || tab === "Review Queue") && (
          <section className="panel action-panel">

            <div className="panel-heading">
              <div>
                <h2>
                  {tab === "Review Queue"
                    ? "Human review queue"
                    : "All action items"}
                </h2>

                <p>
                  Inspect extracted commitments and supporting transcript evidence.
                </p>
              </div>
            </div>

            <div className="search-wrap">
              <Search size={15} />

              <input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search action, owner or meeting…"
              />
            </div>

            {tab === "Review Queue" && !loading && (
              <div className="review-guidance">
                <strong>Review priority</strong>
                <p>
                  Low confidence items appear first. Confidence is a heuristic
                  estimate, not a measured probability. Please verify every
                  action against its transcript evidence before approving it.
                </p>

                <div className="confidence-legend">
                  <span className="confidence-badge confidence-high">
                    High · 85–100%
                  </span>

                  <span className="confidence-badge confidence-medium">
                    Medium · 65–84%
                  </span>

                  <span className="confidence-badge confidence-low">
                    Low · Below 65%
                  </span>
                </div>
              </div>
            )}

            <ItemsList
              items={tab === "Review Queue" ? reviewQueueItems : filtered}
              loading={loading}
              onReview={review}
            />

          </section>
        )}

        {/* MEETINGS */}

        {tab === "Meetings" && (
          <section className="panel">

            <div className="panel-heading">
              <div>
                <h2>Meeting library</h2>
                <p>
                  Transcripts processed in this local workspace.
                </p>
              </div>
            </div>

            {loading ? (
              <Loading />
            ) : dashboard.recent_meetings.length ? (

              dashboard.recent_meetings.map((m) => (
                <Meeting
                  key={m.id}
                  meeting={m}
                  onDelete={deleteMeeting}
                  deleting={deletingMeetingId === m.id}
                />
              ))

            ) : (
              <Empty text="Your meeting library is empty. Upload a .txt transcript to begin." />
            )}

          </section>
        )}

        {/* ANALYTICS */}

        {tab === "Analytics" && (
          <section className="panel">

            <div className="panel-heading">
              <div>
                <h2>Evaluation overview</h2>
                <p>
                  Metrics require manually annotated ground truth.
                </p>
              </div>
            </div>

            <div className="analytics-empty">
              <Activity size={28} />

              <strong>No benchmark dataset connected</strong>

              <span>
                Use POST /api/evaluate with annotated expected actions
                and predictions to calculate precision, recall and F1.
              </span>
            </div>

            <p className="disclaimer">
              Do not treat demo rule-based output or heuristic confidence
              scores as measured model performance.
            </p>

          </section>
        )}

        <style jsx global>{`
          .review-guidance {
            margin: 18px 0;
            padding: 15px 16px;
            border: 1px solid #dce8f0;
            border-radius: 10px;
            background: #f8fbfd;
          }

          .review-guidance strong {
            color: #23384a;
            font-size: 14px;
          }

          .review-guidance p {
            margin: 6px 0 12px;
            color: #617487;
            font-size: 13px;
            line-height: 1.55;
          }

          .confidence-legend,
          .confidence-details {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 7px;
          }

          .confidence-badge {
            display: inline-flex;
            align-items: center;
            width: fit-content;
            padding: 4px 8px;
            border-radius: 999px;
            font-size: 11px;
            font-weight: 600;
            line-height: 1.4;
          }

          .confidence-high {
            color: #24734d;
            background: #edf8f1;
            border: 1px solid #d3eadb;
          }

          .confidence-medium {
            color: #8a641b;
            background: #fff8e9;
            border: 1px solid #f0e2bd;
          }

          .confidence-low {
            color: #a9443e;
            background: #fff1f0;
            border: 1px solid #f0d4d1;
          }

          .confidence-details {
            margin-top: 9px;
          }

          .review-reason {
            color: #7a6670;
            font-size: 11px;
          }
        `}</style>

        <footer>
          MeetMind AI <span>•</span> MVP preview <span>•</span> Local data stays on this machine
        </footer>

      </main>

    </div>
  );
}


// --------------------------------------------------
// STAT CARD
// --------------------------------------------------

function Stat({
  label,
  value,
  icon
}: {
  label: string;
  value: number;
  icon: React.ReactNode;
}) {
  return (
    <div className="stat-card">

      <div className="stat-top">
        <span>{label}</span>
        <div className="stat-icon">{icon}</div>
      </div>

      <div className="stat-number">{value}</div>

      <div className="stat-caption">
        Across your workspace
      </div>

    </div>
  );
}


// --------------------------------------------------
// MEETING ROW WITH DELETE BUTTON
// --------------------------------------------------

function Meeting({
  meeting,
  onDelete,
  deleting = false
}: {
  meeting: MeetingRecord;
  onDelete?: (meeting: MeetingRecord) => void;
  deleting?: boolean;
}) {
  return (
    <div className="meeting-row">

      <div className="meeting-icon">
        <FileText size={17} />
      </div>

      <div className="meeting-info">
        <strong>{meeting.title}</strong>

        <span>
          {new Date(meeting.created_at + "Z").toLocaleString()}
        </span>
      </div>

      <span className="count-tag">
        {meeting.item_count} actions
      </span>

      {onDelete && (
        <button
          type="button"
          onClick={() => onDelete(meeting)}
          disabled={deleting}
          title="Delete meeting"
          aria-label={`Delete ${meeting.title}`}
          style={{
            display: "inline-flex",
            alignItems: "center",
            justifyContent: "center",
            padding: "8px",
            marginLeft: "8px",
            border: "1px solid #f2d6d3",
            borderRadius: "8px",
            background: "#fffafa",
            color: "#c65b54",
            cursor: deleting ? "not-allowed" : "pointer",
            opacity: deleting ? 0.5 : 1
          }}
        >
          {deleting ? (
            <Loader2 size={15} className="spin" />
          ) : (
            <Trash2 size={15} />
          )}
        </button>
      )}

    </div>
  );
}


// --------------------------------------------------
// ACTION ITEMS LIST WITH EVIDENCE EXPLANATIONS
// --------------------------------------------------

function ItemsList({
  items,
  loading,
  onReview
}: {
  items: Item[];
  loading: boolean;
  onReview: (
    item: Item,
    status: "approved" | "rejected"
  ) => void;
}) {
  if (loading) return <Loading />;

  if (!items.length) {
    return (
      <Empty text="No action items yet. Upload a transcript containing clear commitments such as “I will send the report by Monday.”" />
    );
  }

  return (
    <div>
      {items.map((item, i) => {
        const isVerified = item.evidence?.verified === true;
        const hasOwner = Boolean(item.owner?.trim());

        const isContextInferred =
          item.commitment_type === "implicit" &&
          item.confidence < 0.65;

        let explanation: string;

        if (!hasOwner) {
          explanation =
            "Missing owner: confirm who accepted responsibility for this task.";
        } else if (!isVerified) {
          explanation =
            "Unverified evidence: check the original transcript before approving.";
        } else if (isContextInferred) {
          explanation =
            "Context-inferred: the task was inferred from the surrounding transcript context.";
        } else if (item.commitment_type === "explicit") {
          explanation =
            "Explicit commitment: the speaker directly stated an intention to do this.";
        } else if (item.commitment_type === "implicit") {
          explanation =
            "Implicit commitment: the speaker accepted responsibility for this task.";
        } else {
          explanation =
            "Unclear extraction type: review the transcript and confirm this task manually.";
        }

        return (
          <div className="action-row" key={item.id ?? i}>

            <div className="action-main">

              <div className="action-title">
                {item.action}
              </div>

              <div className="action-meta">
                <span>
                  {item.owner || "Owner unassigned"}
                </span>

                <span>
                  {item.deadline
                    ? `Due ${item.deadline}`
                    : "No deadline stated"}
                </span>

                <span>
                  {Math.round(item.confidence * 100)}% heuristic confidence
                </span>
              </div>

              <div className="confidence-details">

                <ConfidenceBadge confidence={item.confidence} />

                <span className="review-reason">
                  {explanation}
                </span>

              </div>

              <blockquote>
                “{item.evidence?.quote || "No evidence quote available"}”

                <small>
                  — {item.evidence?.speaker || "Transcript"}
                </small>
              </blockquote>

              <div className="verification">

                {isVerified ? (
                  <>
                    <CheckCircle2 size={13} />
                    Exact evidence found · {item.commitment_type} commitment
                  </>
                ) : (
                  <span
                    style={{
                      color: "#b54740",
                      display: "inline-flex",
                      alignItems: "center",
                      gap: "5px"
                    }}
                  >
                    <ShieldCheck size={13} />
                    Evidence requires manual verification
                  </span>
                )}

              </div>

            </div>

            <div className="review-actions">

              {item.status === "approved" ? (
                <span className="approved-tag">
                  <Check size={13} /> Approved
                </span>
              ) : item.status === "rejected" ? (
                <span className="rejected-tag">
                  Rejected
                </span>
              ) : (
                <>
                  <button
                    className="approve-btn"
                    onClick={() => onReview(item, "approved")}
                    title="Approve"
                    aria-label={`Approve ${item.action}`}
                  >
                    <Check size={15} />
                  </button>

                  <button
                    className="reject-btn"
                    onClick={() => onReview(item, "rejected")}
                    title="Reject"
                    aria-label={`Reject ${item.action}`}
                  >
                    <X size={15} />
                  </button>
                </>
              )}

            </div>

          </div>
        );
      })}
    </div>
  );
}


// --------------------------------------------------
// CONFIDENCE BADGE
// --------------------------------------------------

function ConfidenceBadge({
  confidence
}: {
  confidence: number;
}) {
  const percentage = Math.round(confidence * 100);

  if (confidence >= 0.85) {
    return (
      <span className="confidence-badge confidence-high">
        High confidence · {percentage}%
      </span>
    );
  }

  if (confidence >= 0.65) {
    return (
      <span className="confidence-badge confidence-medium">
        Medium confidence · {percentage}%
      </span>
    );
  }

  return (
    <span className="confidence-badge confidence-low">
      Low confidence · {percentage}%
    </span>
  );
}


// --------------------------------------------------
// LOADING AND EMPTY STATES
// --------------------------------------------------

function Loading() {
  return (
    <div className="empty">
      <Loader2 className="spin" size={17} />
      Loading workspace…
    </div>
  );
}

function Empty({
  text
}: {
  text: string;
}) {
  return (
    <div className="empty">
      {text}
    </div>
  );
}