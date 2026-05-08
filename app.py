"""
app.py — Med-Audit-Swarm Streamlit Dashboard (Phase 4).
The "AMD Performance" UI with real-time Thought Trace.
"""

import streamlit as st
import threading
import time
import tempfile
import os
from datetime import datetime

# ── Page Config ──────────────────────────────────────────────
st.set_page_config(
    page_title="Med-Audit-Swarm · AMD MI300X",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ───────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
    --bg-primary: #0a0e17;
    --bg-secondary: #111827;
    --bg-card: #1a1f2e;
    --accent-red: #ef4444;
    --accent-amber: #f59e0b;
    --accent-green: #10b981;
    --accent-blue: #3b82f6;
    --accent-purple: #8b5cf6;
    --accent-cyan: #06b6d4;
    --text-primary: #f1f5f9;
    --text-secondary: #94a3b8;
    --border: #1e293b;
    --glow-red: 0 0 20px rgba(239,68,68,0.3);
    --glow-green: 0 0 20px rgba(16,185,129,0.3);
    --glow-blue: 0 0 20px rgba(59,130,246,0.3);
}

div[data-testid="stMetric"] {
    background-color: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 15px 20px;
    box-shadow: 0 4px 15px rgba(139, 92, 246, 0.08); /* soft purple glow */
}

.amd-highlight {
    background: linear-gradient(90deg, #ed1c24, #ff8c00);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 800;
}

.stApp {
    background: var(--bg-primary) !important;
    font-family: 'Inter', sans-serif !important;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f1520 0%, #1a1035 100%) !important;
    border-right: 1px solid var(--border) !important;
}

.hero-badge {
    display: inline-flex; align-items: center; gap: 8px;
    background: linear-gradient(135deg, rgba(139,92,246,0.15), rgba(6,182,212,0.15));
    border: 1px solid rgba(139,92,246,0.3);
    border-radius: 100px; padding: 6px 16px;
    font-size: 0.75rem; font-weight: 600; color: #a78bfa;
    text-transform: uppercase; letter-spacing: 1.5px;
    margin-bottom: 12px;
}

.hero-title {
    font-size: 2.8rem; font-weight: 900; line-height: 1.1;
    background: linear-gradient(135deg, #f1f5f9 0%, #8b5cf6 50%, #06b6d4 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    margin-bottom: 8px;
}

.hero-sub {
    color: var(--text-secondary); font-size: 1rem; font-weight: 400;
    margin-bottom: 24px;
}

.status-card {
    background: var(--bg-card); border: 1px solid var(--border);
    border-radius: 12px; padding: 16px 20px;
    margin-bottom: 12px;
    transition: all 0.3s ease;
}
.status-card:hover { border-color: rgba(139,92,246,0.4); }

.status-dot {
    display: inline-block; width: 8px; height: 8px;
    border-radius: 50%; margin-right: 8px;
}
.status-dot.green { background: var(--accent-green); box-shadow: var(--glow-green); }
.status-dot.red   { background: var(--accent-red);   box-shadow: var(--glow-red);   }
.status-dot.blue  { background: var(--accent-blue);  box-shadow: var(--glow-blue);  }

.metric-row {
    display: flex; justify-content: space-between; align-items: center;
    padding: 8px 0; border-bottom: 1px solid rgba(255,255,255,0.05);
}
.metric-label { color: var(--text-secondary); font-size: 0.8rem; }
.metric-value { color: var(--text-primary); font-weight: 600; font-size: 0.85rem; }

.thought-trace {
    background: #0d1117; border: 1px solid #21262d;
    border-radius: 8px; padding: 12px; margin: 4px 0;
    font-family: 'JetBrains Mono', monospace; font-size: 0.72rem;
    color: #8b949e; max-height: 400px; overflow-y: auto;
    line-height: 1.6;
}
.thought-line { padding: 2px 0; }
.thought-ts   { color: #484f58; margin-right: 8px; }
.thought-agent { color: #a78bfa; font-weight: 600; }
.thought-action { color: #58a6ff; }
.thought-tool   { color: #f0883e; }

.red-flag {
    background: linear-gradient(135deg, rgba(239,68,68,0.1), rgba(239,68,68,0.05));
    border: 1px solid rgba(239,68,68,0.3); border-left: 4px solid var(--accent-red);
    border-radius: 8px; padding: 16px; margin: 8px 0;
}
.caution-flag {
    background: linear-gradient(135deg, rgba(245,158,11,0.1), rgba(245,158,11,0.05));
    border: 1px solid rgba(245,158,11,0.3); border-left: 4px solid var(--accent-amber);
    border-radius: 8px; padding: 16px; margin: 8px 0;
}
.safe-flag {
    background: linear-gradient(135deg, rgba(16,185,129,0.1), rgba(16,185,129,0.05));
    border: 1px solid rgba(16,185,129,0.3); border-left: 4px solid var(--accent-green);
    border-radius: 8px; padding: 16px; margin: 8px 0;
}

.output-section {
    background: var(--bg-card); border: 1px solid var(--border);
    border-radius: 16px; padding: 24px; margin-top: 16px;
}

.stTextArea textarea {
    background: var(--bg-card) !important; color: var(--text-primary) !important;
    border: 1px solid var(--border) !important; border-radius: 8px !important;
    font-family: 'JetBrains Mono', monospace !important; font-size: 0.85rem !important;
}

div.stButton > button {
    background: linear-gradient(135deg, #8b5cf6 0%, #06b6d4 100%) !important;
    color: white !important; border: none !important;
    border-radius: 10px !important; padding: 12px 32px !important;
    font-weight: 700 !important; font-size: 1rem !important;
    letter-spacing: 0.5px; width: 100%;
    transition: all 0.3s ease !important;
}
div.stButton > button:hover {
    box-shadow: 0 0 30px rgba(139,92,246,0.4) !important;
    transform: translateY(-1px);
}

.pulse { animation: pulse 2s infinite; }
@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
}
</style>
""", unsafe_allow_html=True)


# ── Session State Init ───────────────────────────────────────
for key, default in {
    "audit_running": False,
    "audit_result": None,
    "thought_lines": [],
    "connection_ok": False,
    "run_time": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


# ── Sidebar ──────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="hero-badge">⚡ <span class="amd-highlight">AMD MI300X</span> Powered</div>', unsafe_allow_html=True)
    st.markdown("## 🛡️ Med-Audit-Swarm")
    st.markdown('<p style="color:#94a3b8;font-size:0.85rem;">Autonomous Clinical Safety Layer</p>', unsafe_allow_html=True)

    st.markdown("---")

    # Connection status
    st.markdown("### 🔌 Connection Status")

    from config import AMD_BASE_URL, AMD_MODEL_NAME
    try:
        import requests
        headers = {}
        from config import AMD_API_KEY
        if AMD_API_KEY and AMD_API_KEY != "EMPTY":
            headers["Authorization"] = f"Bearer {AMD_API_KEY}"
        resp = requests.get(f"{AMD_BASE_URL.rstrip('/')}/models", headers=headers, timeout=5)
        connected = resp.status_code == 200
    except Exception:
        connected = False

    st.session_state.connection_ok = connected
    dot_class = "green" if connected else "red"
    status_text = "Connected" if connected else "Offline"

    st.markdown(f'''
    <div class="status-card">
        <div class="metric-row">
            <span class="metric-label">vLLM Server</span>
            <span class="metric-value"><span class="status-dot {dot_class}"></span>{status_text}</span>
        </div>
        <div class="metric-row">
            <span class="metric-label">GPU</span>
            <span class="metric-value amd-highlight">AMD Instinct MI300X</span>
        </div>
        <div class="metric-row">
            <span class="metric-label">Model</span>
            <span class="metric-value" style="font-size:0.72rem;">{AMD_MODEL_NAME.split("/")[-1]}</span>
        </div>
        <div class="metric-row" style="border:none;">
            <span class="metric-label">Endpoint</span>
            <span class="metric-value" style="font-size:0.65rem;">{AMD_BASE_URL[:40]}…</span>
        </div>
    </div>
    ''', unsafe_allow_html=True)

    st.markdown("---")

    # Thought Trace Feed
    st.markdown("### 🧠 Thought Trace")
    st.markdown('<p style="color:#64748b;font-size:0.75rem;">Live agent reasoning from <span class="amd-highlight">AMD MI300X</span></p>', unsafe_allow_html=True)

    def render_thought_lines(lines, slice_last=None):
        lines_html = ""
        for tl in (lines[-slice_last:] if slice_last else lines):
            content = tl["content"]
            css_class = "thought-line"
            if "Agent:" in content or "agent" in content.lower():
                css_class += " thought-agent"
            elif "Action:" in content or "Tool:" in content:
                css_class += " thought-action"
            lines_html += f'<div class="{css_class}"><span class="thought-ts">[{tl["timestamp"]}]</span> {content}</div>'
        st.markdown(f'<div class="thought-trace">{lines_html}</div>', unsafe_allow_html=True)

    if st.session_state.audit_result and not st.session_state.get("audit_running", False):
        with st.expander('🔍 View Raw Agent Reasoning', expanded=False):
            if st.session_state.thought_lines:
                render_thought_lines(st.session_state.thought_lines)
            else:
                st.markdown("_No logs available._")
    else:
        thought_container = st.container(height=350)
        with thought_container:
            if st.session_state.thought_lines:
                render_thought_lines(st.session_state.thought_lines, slice_last=50)
            else:
                st.markdown(
                    '<div class="thought-trace" style="text-align:center;padding:40px 12px;color:#484f58;">'
                    '⏳ Waiting for audit to begin…<br><span style="font-size:0.65rem;">Agent reasoning will stream here in real-time</span>'
                    '</div>',
                    unsafe_allow_html=True,
                )

    st.markdown("---")
    st.markdown(
        '<p style="color:#475569;font-size:0.7rem;text-align:center;">'
        'Built for AMD Instinct MI300X<br/>CrewAI + vLLM + Qwen2.5-72B</p>',
        unsafe_allow_html=True,
    )


# ── Main Area ────────────────────────────────────────────────
st.markdown('<div class="hero-badge">🏥 Clinical Safety Audit System</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-title">Med-Audit-Swarm</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">Autonomous multi-agent drug interaction auditor powered by '
    'AMD Instinct MI300X · Zero-hallucination clinical safety</div>',
    unsafe_allow_html=True,
)

# ── Input Section ────────────────────────────────────────────
col_input, col_spacer, col_output = st.columns([5, 0.5, 5])

with col_input:
    st.markdown("### 📋 Patient Record Input")

    input_mode = st.radio(
        "Input method", ["📝 Text Input", "📄 PDF Upload"],
        horizontal=True, label_visibility="collapsed",
    )

    patient_text = ""

    if input_mode == "📝 Text Input":
        patient_text = st.text_area(
            "Paste patient record or prescription data",
            height=320,
            placeholder=(
                "Patient: John Doe, 67M\n"
                "Medications:\n"
                "  - Warfarin 5mg daily (DVT prophylaxis)\n"
                "  - Aspirin 325mg daily\n"
                "  - Metformin 1000mg BID (Type 2 DM)\n"
                "  - Lisinopril 20mg daily (HTN)\n"
                "Allergies: Penicillin (anaphylaxis)\n"
                "Conditions: Atrial fibrillation, CKD Stage 3, Type 2 Diabetes\n"
                "New Rx: Ibuprofen 600mg TID for knee pain"
            ),
        )
    else:
        uploaded_pdf = st.file_uploader("Upload a patient record PDF", type=["pdf"])
        if uploaded_pdf:
            # Extract text and store in session so it persists across reruns
            if "pdf_extracted_text" not in st.session_state or st.session_state.get("_last_pdf_name") != uploaded_pdf.name:
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                    tmp.write(uploaded_pdf.read())
                    tmp_path = tmp.name
                from pdf_parser import extract_text_from_pdf
                st.session_state.pdf_extracted_text = extract_text_from_pdf(tmp_path)
                st.session_state._last_pdf_name = uploaded_pdf.name
                os.unlink(tmp_path)

            patient_text = st.text_area(
                "Extracted Text (editable)",
                value=st.session_state.pdf_extracted_text,
                height=280,
                key="pdf_text_area",
            )
        else:
            st.info("📄 Upload a PDF medical report to auto-extract patient data.")

    # Demo data button
    if st.button("🧪 Load Demo Case (Warfarin + Aspirin + Ibuprofen)"):
        patient_text = (
            "PATIENT RECORD — DEMO\n"
            "═══════════════════════════════════════\n"
            "Name: Eleanor Vance  |  Age: 72  |  Sex: Female\n"
            "MRN: 2024-MAS-0042  |  Date: 2024-12-15\n\n"
            "CHIEF COMPLAINT: Persistent knee pain, requesting pain relief.\n\n"
            "ACTIVE CONDITIONS:\n"
            "  • Atrial Fibrillation (chronic, on anticoagulation)\n"
            "  • Chronic Kidney Disease — Stage 3b (eGFR 38 mL/min)\n"
            "  • Type 2 Diabetes Mellitus (controlled, A1c 7.1%)\n"
            "  • Hypertension (controlled)\n"
            "  • Osteoarthritis — bilateral knees\n"
            "  • History of GI bleed (2022, NSAID-related)\n\n"
            "CURRENT MEDICATIONS:\n"
            "  1. Warfarin 5mg PO daily (INR target 2.0–3.0, last INR 2.8)\n"
            "  2. Aspirin 81mg PO daily\n"
            "  3. Metformin 500mg PO BID\n"
            "  4. Lisinopril 10mg PO daily\n"
            "  5. Atorvastatin 40mg PO at bedtime\n"
            "  6. Omeprazole 20mg PO daily\n\n"
            "ALLERGIES:\n"
            "  • Penicillin → Anaphylaxis\n"
            "  • Sulfa drugs → Rash\n\n"
            "NEW PRESCRIPTION REQUEST:\n"
            "  → Ibuprofen 600mg PO TID for knee pain\n"
            "  → Tramadol 50mg PO Q6H PRN severe pain\n\n"
            "LAB VALUES (last 30 days):\n"
            "  Serum Creatinine: 1.8 mg/dL (elevated)\n"
            "  eGFR: 38 mL/min\n"
            "  INR: 2.8\n"
            "  A1c: 7.1%\n"
            "  Platelet count: 195,000/μL\n"
        )
        st.rerun()

    # Run Audit Button
    run_clicked = st.button("🚀 Run Safety Audit on MI300X", type="primary", use_container_width=True)


# ── Execution Logic ──────────────────────────────────────────
if run_clicked and patient_text.strip():
    with col_output:
        st.markdown("### 🔍 Safety Audit Report")
        status_placeholder = st.empty()
        status_placeholder.markdown(
            '<div class="status-card"><span class="status-dot blue pulse"></span> '
            '<strong>Agents working on AMD MI300X…</strong></div>',
            unsafe_allow_html=True,
        )

        progress = st.progress(0, text="Initializing swarm…")

        # Capture thoughts
        from thought_capture import ThoughtCapture
        tc = ThoughtCapture()

        def _run_crew():
            tc.start()
            try:
                from crew import run_audit
                result = run_audit(patient_text)
                st.session_state.audit_result = result
            except Exception as e:
                import traceback
                print(f"\\n[!] CRITICAL CREW ERROR: {str(e)}\\n")
                traceback.print_exc()
                st.session_state.audit_result = {
                    "extraction": "",
                    "audit": "",
                    "full_output": f"❌ Error: {str(e)}",
                    "error": True,
                }
            finally:
                tc.stop()

        start_time = time.time()
        timeout_seconds = 300  # 5 min max to prevent infinite hang
        from streamlit.runtime.scriptrunner import add_script_run_ctx
        st.session_state.audit_running = True
        thread = threading.Thread(target=_run_crew, daemon=True)
        add_script_run_ctx(thread)
        thread.start()

        # Poll for updates with timeout guard
        try:
            step = 0
            while thread.is_alive():
                step += 1
                elapsed = time.time() - start_time
                new_lines = tc.get_lines()
                st.session_state.thought_lines = new_lines

                # Timeout guard — break out if API is hanging
                if elapsed > timeout_seconds:
                    tc.stop()
                    st.session_state.audit_result = {
                        "extraction": "",
                        "audit": "",
                        "full_output": f"❌ Timeout: execution exceeded {timeout_seconds}s. This is likely due to API rate limits or a hanging request.",
                        "error": True,
                    }
                    break

                pct = min(95, int((elapsed / 120) * 100))  # Estimate ~2 min
                if any("Pharmacist" in l.get("content", "") for l in new_lines):
                    progress.progress(min(pct, 45), text="🧪 Clinical Pharmacist extracting…")
                elif any("Auditor" in l.get("content", "") for l in new_lines):
                    progress.progress(min(pct, 85), text="🔬 Toxicology Auditor analyzing…")
                else:
                    progress.progress(pct, text=f"⚡ Processing on MI300X… ({elapsed:.0f}s)")

                time.sleep(1.5)

        except Exception as e:
            st.error(f"API or Execution Error: {str(e)}")
            st.session_state.audit_result = {
                "extraction": "",
                "audit": "",
                "full_output": f"❌ Error: {str(e)}",
                "error": True,
            }
        finally:
            st.session_state.audit_running = False
            # Always clean up — spinner stops regardless of success or failure
            st.session_state.run_time = time.time() - start_time
            st.session_state.thought_lines = tc.get_lines()
            if st.session_state.audit_result and st.session_state.audit_result.get("error"):
                progress.progress(100, text="❌ Audit failed — see error below")
                st.error(st.session_state.audit_result["full_output"])
            else:
                progress.progress(100, text="✅ Audit complete!")
            st.rerun()


def display_extraction_data(text):
    if not text:
        st.markdown("_No extraction data._")
        return
        
    lines = text.split('\n')
    table_lines = []
    in_table = False
    
    def render_table(lines_to_render):
        data_lines = [l for l in lines_to_render if not all(c in '|-\n\r \t' for c in l)]
        if len(data_lines) < 2:
            st.markdown('\n'.join(lines_to_render))
            return
            
        import pandas as pd
        import io
        csv_data = "\n".join(data_lines)
        try:
            df = pd.read_csv(io.StringIO(csv_data), sep='|', skipinitialspace=True).dropna(axis=1, how='all')
            df.columns = df.columns.str.strip()
            for col in df.columns:
                if df[col].dtype == 'object':
                    df[col] = df[col].str.strip()
            st.dataframe(df, use_container_width=True, hide_index=True)
        except Exception:
            st.markdown('\n'.join(lines_to_render))

    for line in lines:
        if line.strip().startswith('|'):
            in_table = True
            table_lines.append(line)
        else:
            if in_table:
                render_table(table_lines)
                table_lines = []
                in_table = False
            st.markdown(line)
            
    if in_table:
        render_table(table_lines)


# ── Display Results ──────────────────────────────────────────
with col_output:
    st.markdown("### 🔍 Safety Audit Report")

    if st.session_state.audit_result:
        result = st.session_state.audit_result

        if result.get("error"):
            st.error(result["full_output"])
        else:
            # Performance metrics
            run_time = st.session_state.run_time or 0
            mc1, mc2, mc3 = st.columns(3)
            mc1.metric("⏱️ Total Time", f"{run_time:.1f}s")
            mc2.metric("🧠 Agents Used", "2")
            mc3.metric("⚡ GPU", "MI300X")

            st.markdown("---")

            # Tabs for extraction vs audit
            tab_audit, tab_extract, tab_raw = st.tabs([
                "🛡️ Safety Audit", "📋 Extraction", "📜 Raw Output"
            ])

            with tab_audit:
                audit_text = result.get("audit", "")
                full_output = result.get("full_output", "")

                # Professional severity banner
                has_red_flag = any(kw in audit_text.upper() for kw in ["RED-FLAG", "RED FLAG", "DO NOT PRESCRIBE", "CRITICAL", "CONTRAINDICATED"])
                has_caution = any(kw in audit_text.upper() for kw in ["CAUTION", "WARNING", "MONITOR"])

                if has_red_flag:
                    st.markdown('<div style="background-color: #ff4b4b; color: white; padding: 8px 16px; border-radius: 20px; font-weight: bold; display: inline-block; margin-bottom: 15px; box-shadow: var(--glow-red); font-size: 0.9rem;">🔴 CRITICAL INTERACTIONS DETECTED</div>', unsafe_allow_html=True)
                    st.markdown('<div class="red-flag">⚠️ This audit has flagged <strong>dangerous drug interactions</strong> that require immediate clinical review.</div>', unsafe_allow_html=True)
                elif has_caution:
                    st.markdown('<div style="background-color: #f59e0b; color: white; padding: 8px 16px; border-radius: 20px; font-weight: bold; display: inline-block; margin-bottom: 15px; font-size: 0.9rem;">🟡 CAUTION ALERTS — Review Required</div>', unsafe_allow_html=True)
                    st.markdown('<div class="caution-flag">This audit has flagged <strong>moderate-risk interactions</strong> that should be monitored closely.</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div style="background-color: #10b981; color: white; padding: 8px 16px; border-radius: 20px; font-weight: bold; display: inline-block; margin-bottom: 15px; box-shadow: var(--glow-green); font-size: 0.9rem;">🟢 NO CRITICAL INTERACTIONS FOUND</div>', unsafe_allow_html=True)
                    st.markdown('<div class="safe-flag">All medication combinations have been verified. Standard monitoring recommended.</div>', unsafe_allow_html=True)

                st.markdown("---")
                st.markdown(audit_text)

                # ── Download Button ──────────────────────────
                st.markdown("---")
                download_content = (
                    "MED-AUDIT-SWARM — SAFETY AUDIT REPORT\n"
                    f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                    f"Processing Time: {run_time:.1f}s\n"
                    "═" * 50 + "\n\n"
                    "── SAFETY AUDIT ──\n\n"
                    f"{audit_text}\n\n"
                    "═" * 50 + "\n\n"
                    "── CLINICAL EXTRACTION ──\n\n"
                    f"{result.get('extraction', 'N/A')}\n"
                )
                st.download_button(
                    label="📥 Download Audit Report (.txt)",
                    data=download_content,
                    file_name=f"safety_audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                    mime="text/plain",
                    use_container_width=True,
                )

            with tab_extract:
                display_extraction_data(result.get("extraction", ""))

            with tab_raw:
                st.code(result.get("full_output", ""), language="markdown")
    else:
        st.markdown(
            '<div class="output-section" style="text-align:center;padding:60px 20px;">'
            '<p style="font-size:3rem;margin-bottom:12px;">🛡️</p>'
            '<p style="color:var(--text-secondary);font-size:1rem;">Paste a patient record and click '
            '<strong>Run Safety Audit</strong> to begin.</p>'
            '<p style="color:#475569;font-size:0.8rem;margin-top:8px;">The agent swarm will analyze '
            'drug interactions on <span class="amd-highlight">AMD MI300X</span></p>'
            '</div>',
            unsafe_allow_html=True,
        )

if run_clicked and not patient_text.strip():
    st.warning("⚠️ Please enter patient data or upload a PDF first.")
