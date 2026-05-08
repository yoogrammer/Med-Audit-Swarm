# 🛡️ Med-Audit-Swarm

> **Autonomous Multi-Agent Clinical Safety Layer — Powered by AMD Instinct MI300X**

Med-Audit-Swarm is an AI-powered drug interaction auditor that uses a **multi-agent swarm** running on **AMD Instinct MI300X** GPUs to catch dangerous prescription conflicts before they reach patients.

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)
![AMD](https://img.shields.io/badge/AMD-MI300X-ED1C24?style=flat-square&logo=amd&logoColor=white)
![CrewAI](https://img.shields.io/badge/CrewAI-Multi--Agent-8B5CF6?style=flat-square)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)

---

## 🏗️ Hardware-Software Synergy

| Layer | Technology | Role |
|-------|-----------|------|
| **GPU** | AMD Instinct MI300X (192GB HBM3) | Hosts Qwen2.5-72B with full precision |
| **Inference** | vLLM on ROCm | High-throughput serving with tensor parallelism |
| **Orchestration** | CrewAI | Multi-agent sequential pipeline |
| **LLM Bridge** | LangChain OpenAI | OpenAI-compatible API to vLLM |
| **UI** | Streamlit | Real-time dashboard with thought traces |

### Why AMD MI300X?

The MI300X's **192GB HBM3** memory allows serving **Qwen2.5-72B-Instruct** at full precision without quantization — critical for medical reasoning where every token matters. Combined with vLLM's continuous batching on ROCm, we achieve **sub-second token latency** for multi-agent workflows.

---

## 🧬 Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    STREAMLIT DASHBOARD                    │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────────┐  │
│  │  PDF/Text     │  │  Safety      │  │  Thought      │  │
│  │  Input        │  │  Report      │  │  Trace Feed   │  │
│  └──────┬───────┘  └──────▲───────┘  └───────▲───────┘  │
└─────────┼─────────────────┼──────────────────┼──────────┘
          │                 │                  │
          ▼                 │                  │
┌─────────────────────────────────────────────────────────┐
│                  CREWAI SEQUENTIAL PIPELINE               │
│                                                           │
│  ┌─────────────────┐      ┌──────────────────────┐       │
│  │ 🧪 PHARMACIST   │─────▶│ 🔬 TOXICOLOGY        │       │
│  │    AGENT         │      │    AUDITOR AGENT      │       │
│  │                  │      │                       │       │
│  │ • Extract meds   │      │ • P450 conflicts      │       │
│  │ • ID allergies   │      │ • Contraindications   │       │
│  │ • Flag gaps      │      │ • Red-flag alerts     │       │
│  └─────────────────┘      └──────────────────────┘       │
└──────────────────────────┬──────────────────────────────┘
                           │
                    ┌──────▼──────┐
                    │  vLLM API   │
                    │ (OpenAI-    │
                    │  compatible)│
                    └──────┬──────┘
                           │
                ┌──────────▼──────────┐
                │  AMD INSTINCT MI300X │
                │  Qwen2.5-72B-Instruct│
                │  192GB HBM3 · ROCm   │
                └─────────────────────┘
```

---

## 🚀 Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/yoogrammer/Med-Audit-Swarm.git
cd Med-Audit-Swarm
python -m venv venv && source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### 2. Configure AMD Endpoint

```bash
cp .env.example .env
# Edit .env with your AMD Developer Cloud endpoint:
# AMD_BASE_URL=http://<YOUR_AMD_IP>:8000/v1
```

### 3. Start vLLM on AMD Cloud

```bash
# On your AMD Developer Cloud instance:
vllm serve Qwen/Qwen2.5-72B-Instruct \
  --tensor-parallel-size 1 \
  --host 0.0.0.0 \
  --port 8000
```

### 4. Launch Dashboard

```bash
streamlit run app.py
```

---

## 🧪 Demo Case: Fatal Interaction Detection

The built-in demo case presents **Eleanor Vance, 72F** with:

| Risk Factor | Details |
|-------------|---------|
| 🔴 **Warfarin + Ibuprofen** | Massive bleeding risk — NSAID inhibits platelet function + displaces warfarin from protein binding |
| 🔴 **CKD Stage 3b + Ibuprofen** | Nephrotoxicity — NSAIDs reduce renal perfusion in compromised kidneys |
| 🔴 **GI Bleed History + NSAID** | Recurrence risk — prior NSAID-induced GI hemorrhage |
| 🟡 **Tramadol + Warfarin** | CYP3A4/CYP2D6 interaction may alter warfarin metabolism |
| 🟡 **Aspirin + Warfarin + Ibuprofen** | Triple threat — compounding bleeding risk |

The agent swarm catches **ALL** of these interactions and issues appropriate alerts.

---

## 📁 Project Structure

```
Med-Audit-Swarm/
├── app.py                  # Streamlit dashboard (Phase 4)
├── agents.py               # Agent definitions (Phase 2 & 3)
├── crew.py                 # CrewAI orchestration pipeline
├── config.py               # AMD/vLLM configuration
├── pdf_parser.py           # PDF extraction engine (Phase 2)
├── thought_capture.py      # Real-time thought trace capture
├── requirements.txt        # Dependencies
├── .env.example            # Environment template
├── .streamlit/
│   └── config.toml         # Streamlit theme
└── sample_records/
    └── demo_case.txt       # Demo patient record
```

---

## 🔒 Safety Philosophy

1. **Zero Hallucination**: Agents are prompted to **never invent** medications or conditions.
2. **Cite Sources**: Every finding must reference the original record text.
3. **Flag Uncertainty**: Ambiguities are surfaced, not silently resolved.
4. **Defense in Depth**: Two independent agents cross-check each other.

---

## 📜 License

MIT License — See [LICENSE](LICENSE) for details.

---

<p align="center">
  <strong>Built with ❤️ for the AMD AI Hackathon</strong><br/>
  <em>Saving lives, one interaction check at a time.</em>
</p>
