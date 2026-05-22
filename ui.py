"""Enterprise Startup Credit Scoring — Staged execution with human-in-the-loop,
live verbose streaming, search audit trail, and professional banking dashboard."""

import streamlit as st
import os
import sys
import io
import queue
import threading
import traceback
import time
from datetime import datetime

from src.startup_credit_scoring.crew import StartupCreditScoring, build_agent_query
from src.startup_credit_scoring.tools.auditable_search import SearchAuditLog
from src.startup_credit_scoring.tools.docx_generator import generate_credit_report, parse_score_from_report

# ──────────────────────────────────────────────
# Page config
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="Credit Scoring — Enterprise Dashboard",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────
# Output capture for real-time streaming
# ──────────────────────────────────────────────
class OutputCapture(io.StringIO):
    """Thread-safe stdout capture that pushes chunks to a queue for live streaming."""

    def __init__(self):
        super().__init__()
        self._chunks: queue.Queue = queue.Queue()

    def write(self, text: str) -> int:
        self._chunks.put(text)
        return super().write(text)

    def flush(self):
        pass

    def get_chunk(self, timeout: float = 0.5):
        try:
            return self._chunks.get(timeout=timeout)
        except queue.Empty:
            return None

    def sentinel(self):
        self._chunks.put(None)


# ──────────────────────────────────────────────
# CSS — Enterprise banking dark theme
# ──────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    background: #080C14;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #060B18 0%, #0D1525 100%);
    border-right: 1px solid #1A2744;
    padding-top: 0;
}
[data-testid="stSidebar"] * { color: #B0BEC5 !important; }
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 { color: #E0E6ED !important; }
[data-testid="stSidebar"] hr { border-color: #1A2744; }
[data-testid="stSidebar"] .stButton > button {
    background: transparent !important;
    border: 1px solid #1A2744 !important;
    color: #B0BEC5 !important;
    border-radius: 6px !important;
    font-size: 0.8rem !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    border-color: #1A73E8 !important;
    color: #1A73E8 !important;
}

/* Main header */
.main-header {
    background: linear-gradient(135deg, #060B18 0%, #0F1D2E 50%, #1A2744 100%);
    border: 1px solid #1A2744;
    border-radius: 10px;
    padding: 1.5rem 2rem;
    margin-bottom: 1rem;
}
.main-header h1 {
    color: #E0E6ED; font-size: 1.6rem; font-weight: 700; margin: 0;
}
.main-header p { color: #64748B; font-size: 0.85rem; margin: 0.2rem 0 0 0; }

/* Score cards */
.score-card {
    background: linear-gradient(135deg, #0D1525 0%, #111B2E 100%);
    border: 1px solid #1A2744;
    border-radius: 10px;
    padding: 1.2rem;
    text-align: center;
    transition: border-color 0.3s;
}
.score-card:hover { border-color: #1A73E8; }

/* Stage gate panel */
.gate-panel {
    background: linear-gradient(135deg, #0D1525, #111B2E);
    border: 1px solid #1A2744;
    border-radius: 10px;
    padding: 1.5rem;
    margin: 1rem 0;
}
.gate-panel h3 { color: #E0E6ED; margin-top: 0; }

/* Output terminal */
.terminal {
    background: #060B18;
    border: 1px solid #1A2744;
    border-radius: 8px;
    padding: 1rem;
    font-family: 'SF Mono', 'JetBrains Mono', 'Fira Code', monospace;
    font-size: 0.78rem;
    color: #94A3B8;
    line-height: 1.55;
    max-height: 600px;
    overflow-y: auto;
    white-space: pre-wrap;
    word-break: break-word;
}
.terminal .agent { color: #58A6FF; font-weight: 600; }
.terminal .search { color: #F59E0B; }
.terminal .result { color: #7EE787; }
.terminal .error { color: #EF4444; }

/* Search audit panel */
.search-entry {
    background: #0D1525;
    border-left: 3px solid #F59E0B;
    border-radius: 4px;
    padding: 0.6rem 0.8rem;
    margin: 0.4rem 0;
    font-size: 0.8rem;
}

/* Step indicator dots */
.step-indicator {
    display: flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.3rem 0;
    font-size: 0.82rem;
}
.step-dot {
    width: 10px; height: 10px;
    border-radius: 50%;
    display: inline-block;
    margin-right: 8px;
}
.dot-running { background: #1A73E8; box-shadow: 0 0 6px #1A73E8; animation: pulse 1.5s infinite; }
.dot-done { background: #10B981; }
.dot-waiting { background: #30363D; }
.dot-rejected { background: #EF4444; }
@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.4; } }

/* Buttons */
div.stButton > button {
    border-radius: 6px !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    transition: all 0.2s !important;
}
.btn-approve button {
    background: linear-gradient(135deg, #10B981, #059669) !important;
    color: white !important;
    border: none !important;
}
.btn-revise button {
    background: linear-gradient(135deg, #F59E0B, #D97706) !important;
    color: white !important;
    border: none !important;
}
.btn-reject button {
    background: linear-gradient(135deg, #EF4444, #DC2626) !important;
    color: white !important;
    border: none !important;
}
.btn-download button {
    background: linear-gradient(135deg, #1A73E8, #1557B0) !important;
    color: white !important;
    border: none !important;
    padding: 0.7rem 2rem !important;
    font-size: 0.95rem !important;
}
div.stButton > button:hover { transform: translateY(-1px); }

/* Custom expander */
[data-testid="stExpander"] {
    background: #0D1525 !important;
    border: 1px solid #1A2744 !important;
    border-radius: 8px !important;
}
[data-testid="stExpander"] .streamlit-expanderHeader {
    color: #B0BEC5 !important;
    font-weight: 600 !important;
}

/* Text inputs */
div[data-testid="stTextInput"] input, div[data-testid="stTextArea"] textarea {
    background: #0D1525 !important;
    border: 1px solid #1A2744 !important;
    color: #E0E6ED !important;
    border-radius: 6px !important;
}
div[data-testid="stTextInput"] input:focus {
    border-color: #1A73E8 !important;
    box-shadow: 0 0 0 1px #1A73E8 !important;
}

/* Report container */
.report-container {
    background: #E0E6ED;
    border-radius: 10px;
    padding: 2rem;
    border: 1px solid #CBD5E1;
    color: #0F172A;
    margin: 1rem 0;
}
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# Session state initialization
# ──────────────────────────────────────────────
defaults = {
    "step": 0,
    "startup_name": "",
    "agent_outputs": [],
    "agent_running": False,
    "runner_thread": None,
    "capture": None,
    "gate_approved": False,
    "revise_feedback": "",
    "final_report": "",
    "final_report_md": "",
    "docx_path": None,
    "crew_instance": None,
    "human_feedback_notes": {},
}

for key, val in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = val

STEP_LABELS = [
    "Input Startup",
    "Financial Analyst",
    "Market Analyst",
    "Team Evaluator",
    "Risk Assessor",
    "Compliance & Decision",
]

AGENT_KEYS = ["financial_analyst", "market_analyst", "team_evaluator", "risk_assessor", "compliance_officer"]
TASK_KEYS = ["financial_analysis_task", "market_analysis_task", "team_evaluation_task", "risk_assessment_task", "compliance_scoring_task"]
AGENT_LABELS = ["Financial Analyst", "Market Analyst", "Team Evaluator", "Risk Assessor", "Compliance & Decision"]

# ──────────────────────────────────────────────
# Sidebar — Progress & controls
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding:1rem 0;">
        <div style="font-size:1.8rem; font-weight:800; color:#E0E6ED; letter-spacing:-0.5px;">
            CREDIT<span style="color:#1A73E8;">SCORE</span>
        </div>
        <div style="font-size:0.7rem; color:#64748B; text-transform:uppercase; letter-spacing:2px;">
            Enterprise Risk Platform
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("###  Assessment Pipeline")

    for i in range(6):
        step_name = STEP_LABELS[i]
        dot_class = "dot-waiting"
        label_color = "#64748B"
        icon = "  "

        if st.session_state.step > i:
            dot_class = "dot-done"
            label_color = "#10B981"
            icon = " ✓"
        elif st.session_state.step == i:
            if st.session_state.agent_running:
                dot_class = "dot-running"
                label_color = "#1A73E8"
                icon = " ▶"
            elif st.session_state.step > 0:
                dot_class = "dot-running"
                label_color = "#F59E0B"
                icon = " ⏸"

        st.markdown(f"""
        <div class="step-indicator">
            <span class="step-dot {dot_class}"></span>
            <span style="color:{label_color}; font-weight:500;">{icon} Step {i}</span>
            <span style="color:#64748B;">{step_name}</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    if st.session_state.step >= 1 and st.session_state.startup_name:
        st.markdown(f"**Assessing:** {st.session_state.startup_name}")
        st.markdown(f"**Started:** {datetime.now().strftime('%H:%M')}")

    st.markdown("---")

    if st.button("⟲  Reset Session", use_container_width=True):
        for key in defaults:
            st.session_state[key] = defaults[key]
        SearchAuditLog.clear()
        st.rerun()

    st.markdown("---")
    st.markdown("**Portfolio Stats**")
    st.metric("Companies Assessed", "1,247")
    st.metric("Avg. Credit Score", "73/100")
    st.metric("Approval Rate", "68%")

# ──────────────────────────────────────────────
# Main content header
# ──────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1> Startup Credit Scoring</h1>
    <p>5-Agent Analysis Pipeline · Real-time Verbose Streaming · Human-in-the-Loop Stage Gates · Full Audit Trail</p>
</div>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# Helper: Run agent in thread
# ──────────────────────────────────────────────
def _run_agent_in_thread(agent, query, capture: OutputCapture, results: list):
    """Run agent.kickoff() in a thread, capturing all stdout."""
    old_stdout = sys.stdout
    sys.stdout = capture
    try:
        result = agent.kickoff(query)
        results.append(result)
    except Exception as e:
        capture.write(f"\n[ERROR] {str(e)}\n{traceback.format_exc()}\n")
    finally:
        sys.stdout = old_stdout
        capture.sentinel()


def start_agent_step(step_idx: int, feedback: str = ""):
    """Start the agent for the given step index (0-4) in a background thread."""
    if st.session_state.crew_instance is None:
        st.session_state.crew_instance = StartupCreditScoring()

    crew_inst = st.session_state.crew_instance
    agent = getattr(crew_inst, AGENT_KEYS[step_idx])()
    task_config = crew_inst.tasks_config[TASK_KEYS[step_idx]]
    description = task_config.get("description", "")

    SearchAuditLog.clear()

    context = None
    if step_idx == 3:
        context = st.session_state.agent_outputs[0:3]
    elif step_idx == 4:
        context = [st.session_state.agent_outputs[3]]

    query = build_agent_query(description, st.session_state.startup_name, context)

    if feedback:
        query += f"\n\n[REVISION INSTRUCTIONS FROM CREDIT OFFICER]: {feedback}\nPlease address the above feedback and improve your analysis accordingly."

    capture = OutputCapture()
    results = []

    thread = threading.Thread(target=_run_agent_in_thread, args=(agent, query, capture, results), daemon=True)

    st.session_state.agent_running = True
    st.session_state.capture = capture
    st.session_state.runner_thread = thread
    st.session_state._agent_results = results
    thread.start()


# ──────────────────────────────────────────────
# Stage 0: Input startup name
# ──────────────────────────────────────────────
if st.session_state.step == 0:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("###  Enter Startup to Evaluate")
        with st.form("startup_form"):
            name = st.text_input(
                "Startup Name",
                placeholder="e.g., Stripe, Notion, OpenAI, Linear",
            )
            submitted = st.form_submit_button("  Begin Assessment", use_container_width=True)

        if submitted and name.strip():
            st.session_state.startup_name = name.strip()
            st.session_state.step = 1
            st.session_state.agent_outputs = []
            st.session_state.gate_approved = False
            st.session_state.final_report = ""
            st.session_state.final_report_md = ""
            st.session_state.docx_path = None
            st.rerun()

        st.markdown("####  Quick Access")
        qc1, qc2 = st.columns(2)
        with qc1:
            if st.button("Stripe", use_container_width=True):
                st.session_state.startup_name = "Stripe"
                st.session_state.step = 1
                st.session_state.agent_outputs = []
                st.session_state.gate_approved = False
                st.session_state.final_report = ""
                st.rerun()
        with qc2:
            if st.button("Notion", use_container_width=True):
                st.session_state.startup_name = "Notion"
                st.session_state.step = 1
                st.session_state.agent_outputs = []
                st.session_state.gate_approved = False
                st.session_state.final_report = ""
                st.rerun()

# ──────────────────────────────────────────────
# Stages 1-5: Agent execution with streaming
# ──────────────────────────────────────────────
elif 1 <= st.session_state.step <= 5:
    step_idx = st.session_state.step - 1
    agent_label = AGENT_LABELS[step_idx]

    # Start agent if not running
    if not st.session_state.agent_running and not st.session_state.gate_approved:
        start_agent_step(step_idx)
        st.rerun()

    # ── Agent is running — show live streaming output ──
    if st.session_state.agent_running:
        capture = st.session_state.capture
        thread = st.session_state.runner_thread

        st.markdown(f"###  ▶ {agent_label} — Analyzing...")

        col_left, col_right = st.columns([3, 1])

        with col_left:
            terminal_placeholder = st.empty()

        with col_right:
            search_placeholder = st.empty()

        # Poll for output chunks and update display
        output_buffer = []
        search_entries_shown = set()
        last_update = 0

        while thread.is_alive():
            chunk = capture.get_chunk(timeout=0.3)
            if chunk:
                output_buffer.append(chunk)

            # Update terminal
            terminal_text = "".join(output_buffer[-200:])
            terminal_placeholder.markdown(
                f'<div class="terminal">{terminal_text}</div>',
                unsafe_allow_html=True,
            )

            # Update search audit
            entries = SearchAuditLog.get_all()
            if entries:
                search_html = '<div style="font-size:0.78rem;">####  Search Audit</div>'
                for e in entries:
                    if e.query not in search_entries_shown:
                        search_entries_shown.add(e.query)
                    snippet = e.result_snippet[:300].replace("<", "&lt;").replace(">", "&gt;")
                    search_html += f"""
                    <div class="search-entry">
                        <div style="color:#F59E0B; font-weight:600; font-size:0.7rem;">{e.timestamp} — Query</div>
                        <div style="color:#E0E6ED; font-size:0.75rem;">{e.query}</div>
                        <div style="color:#94A3B8; font-size:0.72rem; margin-top:4px; max-height:200px; overflow-y:auto;">{snippet}</div>
                    </div>
                    """
                search_placeholder.markdown(search_html, unsafe_allow_html=True)

            time.sleep(0.15)

        # Drain remaining chunks
        while True:
            chunk = capture.get_chunk(timeout=0.1)
            if chunk is None:
                break
            output_buffer.append(chunk)

        # Final update
        terminal_text = "".join(output_buffer)
        terminal_placeholder.markdown(
            f'<div class="terminal">{terminal_text[-3000:]}</div>',
            unsafe_allow_html=True,
        )

        # Store result
        results = st.session_state.get("_agent_results", [])
        if results:
            raw_output = results[0].raw if hasattr(results[0], 'raw') else str(results[0])
            st.session_state.agent_outputs.append(raw_output)
        else:
            raw_output = terminal_text
            st.session_state.agent_outputs.append(raw_output)

        st.session_state.agent_running = False
        st.rerun()

    # ── Stage Gate: Human Approval ──
    else:
        # Agent done, waiting for gate
        st.markdown(f"### ⏸  {agent_label} — Awaiting Review")

        col_left, col_right = st.columns([3, 1])

        with col_left:
            output = st.session_state.agent_outputs[step_idx] if step_idx < len(st.session_state.agent_outputs) else ""
            st.markdown(f'<div class="terminal">{output[:3000]}</div>', unsafe_allow_html=True)

        with col_right:
            entries = SearchAuditLog.get_all()
            if entries:
                search_html = '<div style="font-size:0.78rem;">####  Search Audit</div>'
                for e in entries:
                    search_html += f"""
                    <div class="search-entry">
                        <div style="color:#F59E0B; font-weight:600; font-size:0.7rem;">{e.timestamp} — Query</div>
                        <div style="color:#E0E6ED; font-size:0.75rem;">{e.query}</div>
                    </div>
                    """
                st.markdown(search_html, unsafe_allow_html=True)

        # Stage gate controls
        st.markdown('<div class="gate-panel">', unsafe_allow_html=True)
        st.markdown(f"<h3>🛡  Stage Gate: {agent_label}</h3>", unsafe_allow_html=True)
        st.markdown('<p style="color:#94A3B8; font-size:0.85rem;">Review the analysis above. Approve to proceed, or provide revision feedback.</p>', unsafe_allow_html=True)

        gc1, gc2, gc3 = st.columns([2, 2, 1])
        with gc1:
            with st.container():
                st.markdown('<div class="btn-approve">', unsafe_allow_html=True)
                if st.button("✓  APPROVE — Proceed to Next Step", use_container_width=True, key=f"approve_{step_idx}"):
                    SearchAuditLog.clear()
                    if st.session_state.step < 5:
                        st.session_state.step += 1
                        st.session_state.gate_approved = False
                    else:
                        st.session_state.step = 6
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)

            feedback = st.text_area(
                "Revision feedback (optional — goes to audit trail)",
                placeholder="e.g., 'Need deeper cash flow analysis' or 'Check competitor X'",
                key=f"feedback_{step_idx}",
                height=70,
            )
        with gc2:
            with st.container():
                st.markdown('<div class="btn-revise">', unsafe_allow_html=True)
                if st.button("↻  REVISE — Rerun This Agent", use_container_width=True, key=f"revise_{step_idx}"):
                    st.session_state.gate_approved = False
                    stored_feedback = feedback
                    if stored_feedback:
                        st.session_state.human_feedback_notes[str(step_idx)] = stored_feedback
                        if len(st.session_state.agent_outputs) > step_idx:
                            st.session_state.agent_outputs[step_idx] += f"\n\n[HUMAN FEEDBACK]: {stored_feedback}"
                    start_agent_step(step_idx, feedback=stored_feedback)
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)

        with gc3:
            with st.container():
                st.markdown('<div class="btn-reject">', unsafe_allow_html=True)
                if st.button("✗  REJECT — Stop Assessment", use_container_width=True, key=f"reject_{step_idx}"):
                    st.session_state.step = 0
                    st.session_state.agent_outputs = []
                    st.session_state.gate_approved = False
                    st.session_state.final_report = ""
                    SearchAuditLog.clear()
                    st.rerun()
                st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

# ──────────────────────────────────────────────
# Stage 6: Final report & score cards
# ──────────────────────────────────────────────
elif st.session_state.step == 6:
    st.markdown(f"###  Assessment Complete — {st.session_state.startup_name}")
    st.success("All 5 agents have completed. Full audit trail available.")

    # Build final report from all outputs
    if not st.session_state.final_report_md:
        all_outputs = st.session_state.agent_outputs
        final_report = "\n\n---\n\n".join(
            f"# {AGENT_LABELS[i]}\n\n{out}" for i, out in enumerate(all_outputs)
        )
        st.session_state.final_report_md = final_report

    report_text = st.session_state.final_report_md

    # Parse scores
    credit_score, risk_rating, confidence = parse_score_from_report(report_text)

    # Score cards
    sc1, sc2, sc3, sc4 = st.columns(4)

    with sc1:
        score_color = "#10B981" if credit_score and credit_score >= 70 else "#F59E0B" if credit_score and credit_score >= 40 else "#EF4444"
        st.markdown(f"""
        <div class="score-card">
            <div style="font-size:0.7rem; color:#64748B; text-transform:uppercase; letter-spacing:1px;">Credit Score</div>
            <div style="font-size:2.8rem; font-weight:800; color:{score_color};">{credit_score or '—'}</div>
            <div style="font-size:0.7rem; color:#64748B;">out of 100</div>
        </div>
        """, unsafe_allow_html=True)

    with sc2:
        rating_map = {'A': '#10B981', 'B': '#34D399', 'C': '#F59E0B', 'D': '#F97316', 'E': '#EF4444', 'F': '#DC2626'}
        rc = rating_map.get(risk_rating, '#94A3B8') if risk_rating else '#94A3B8'
        st.markdown(f"""
        <div class="score-card">
            <div style="font-size:0.7rem; color:#64748B; text-transform:uppercase; letter-spacing:1px;">Risk Rating</div>
            <div style="font-size:2.8rem; font-weight:800; color:{rc};">{risk_rating or '—'}</div>
            <div style="font-size:0.7rem; color:#64748B;">A–F scale</div>
        </div>
        """, unsafe_allow_html=True)

    with sc3:
        cc = {'High': '#10B981', 'Medium': '#F59E0B', 'Low': '#EF4444'}.get(confidence, '#94A3B8')
        st.markdown(f"""
        <div class="score-card">
            <div style="font-size:0.7rem; color:#64748B; text-transform:uppercase; letter-spacing:1px;">Confidence</div>
            <div style="font-size:2rem; font-weight:800; color:{cc}; padding-top:0.5rem;">{confidence or '—'}</div>
            <div style="font-size:0.7rem; color:#64748B;">evidence quality</div>
        </div>
        """, unsafe_allow_html=True)

    with sc4:
        decision = "PENDING"
        dc = "#94A3B8"
        if "APPROVE" in report_text.upper() and "DEN" not in report_text.upper():
            decision = "APPROVED"
            dc = "#10B981"
        elif "DEN" in report_text.upper():
            decision = "DENIED"
            dc = "#EF4444"
        elif "CONDITIONAL" in report_text.upper():
            decision = "CONDITIONAL"
            dc = "#F59E0B"
        st.markdown(f"""
        <div class="score-card">
            <div style="font-size:0.7rem; color:#64748B; text-transform:uppercase; letter-spacing:1px;">Decision</div>
            <div style="font-size:1.5rem; font-weight:800; color:{dc}; padding-top:0.5rem;">{decision}</div>
            <div style="font-size:0.7rem; color:#64748B;">final determination</div>
        </div>
        """, unsafe_allow_html=True)

    # Full report
    st.markdown("---")
    st.markdown("###  Full Credit Assessment Report")

    with st.expander(" View Complete Audit Trail & Report", expanded=True):
        st.markdown(report_text.replace("```", ""))

    # Generate DOCX
    st.markdown("---")
    st.markdown("###  Download Official Report")

    if not st.session_state.docx_path:
        try:
            st.session_state.docx_path = generate_credit_report(
                report_text, st.session_state.startup_name,
                credit_score=credit_score,
                risk_rating=risk_rating,
                confidence=confidence,
            )
        except Exception as e:
            st.error(f"DOCX generation error: {e}")
            st.session_state.docx_path = None

    if st.session_state.docx_path and os.path.exists(st.session_state.docx_path):
        with open(st.session_state.docx_path, "rb") as f:
            docx_bytes = f.read()
        col_dl, _ = st.columns([1, 2])
        with col_dl:
            with st.container():
                st.markdown('<div class="btn-download">', unsafe_allow_html=True)
                st.download_button(
                    label="  Download Full Report (.docx)",
                    data=docx_bytes,
                    file_name=f"{st.session_state.startup_name}_credit_report_{datetime.now().strftime('%Y%m%d_%H%M')}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True,
                )
                st.markdown('</div>', unsafe_allow_html=True)
