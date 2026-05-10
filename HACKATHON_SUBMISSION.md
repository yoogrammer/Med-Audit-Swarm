<div align="center">
  <h1>🛡️ Med-Audit-Swarm</h1>
  <p><strong>Autonomous Clinical Safety Layer Powered by AMD Instinct MI300X</strong></p>
</div>

---

## 1. Elevator Pitch
**Med-Audit-Swarm** is an autonomous, multi-agent AI clinical safety layer that intercepts electronic medical records to detect lethal drug-drug interactions and patient contraindications. Powered by Qwen 2.5 72B on AMD Instinct MI300X hardware, it utilizes a "Zero-Hallucination" prompt architecture to provide high-stakes pharmacovigilance without the danger of generative AI hallucinations.

## 2. The Problem We Solve
**Prescription errors are a leading cause of preventable harm in healthcare.**
Legacy Electronic Medical Record (EMR) systems attempt to prevent these errors using static, rule-based alerts. However, these systems generate so many low-priority warnings that physicians suffer from **alert fatigue**—routinely ignoring critical warnings in a sea of minor pop-ups. 

On the other hand, relying on standard Generative LLMs for clinical review is incredibly dangerous. Standard models are "people-pleasers"; they are known to hallucinate drug interactions or invent medical data to satisfy a prompt, which is a lethal liability in clinical settings. 

## 3. The Med-Audit-Swarm Solution
Med-Audit-Swarm replaces rigid rule-based systems and unpredictable monolithic LLMs with a **Multi-Agent Swarm Approach**. 

Instead of asking one AI to "check for safety," we divide the task into isolated clinical personas:
1. **The Clinical Pharmacist Agent:** Strips away the noise from the raw EMR/PDF and structures the data (Meds, Allergies, Conditions).
2. **The Toxicology Auditor Agent:** Cross-references the Pharmacist's extracted data against established pharmacological science, looking specifically for metabolic conflicts and contraindications.

Because the agents challenge each other and pass data sequentially, the system acts as a highly disciplined clinical team, drastically reducing hallucination risk and delivering only high-confidence safety alerts.

## 4. Key Features
* **Zero-Hallucination Safety Layer:** Strict prompt constraints ("NEVER invent medications", "Base ALL findings on established pharmacological evidence") force the agents to explicitly state when drugs are safe, preventing hallucinated dangers and eliminating alert fatigue.
* **Deep Pharmacological Analysis:** The Auditor agent is explicitly programmed to run Cytochrome P450 enzyme conflict analysis, checking for CYP3A4, CYP2D6, CYP2C9 inhibitors/inducers, alongside direct pharmacodynamic interactions (like Serotonin Syndrome and QT prolongation).
* **Automated PDF Parsing:** Clinical EMR exports are rarely clean text. The application uses `pdfplumber` to ingest and parse unstructured medical documents instantly.
* **Dynamic Clinical Dashboard:** A glassmorphic, enterprise-grade Streamlit UI provides clear, actionable "RED-FLAG" and "CAUTION" HTML pill badges, allowing doctors to read the final safety report or dive into the "Thought Trace" to see the Swarm's raw reasoning.

## 5. How We Built It (The Architecture)
**Hardware Target:** AMD Instinct MI300X pipeline (via vLLM) for unparalleled, private medical inferencing speeds.
**Model:** Qwen 2.5 72B Instruct (accessed via Fireworks AI / Groq API for the live demo).
**Orchestration Framework:** **CrewAI** handles the multi-agent pipeline and sequential process delegation.
**Frontend Interface:** **Streamlit** SDK hosted on Hugging Face Spaces.

**The Communication Flow:**
1. The physician uploads a PDF or pastes a patient record into the Streamlit UI.
2. The **Clinical Pharmacist** (Agent 1, Temperature = 0.05 for near-determinism) parses the text and builds Markdown tables of Verified Medications and Confirmed Allergies.
3. The **Toxicology Auditor** (Agent 2, Temperature = 0.1) ingests Agent 1's structured output as its context. It runs the 5-step safety audit protocol.
4. The backend streams the real-time reasoning (the "Thought Trace") directly to the Streamlit UI.
5. The final output is rendered natively using pandas DataFrames and custom CSS badges for immediate clinical review.

## 6. Challenges We Ran Into
The most significant challenge was the innate tendency of LLMs to hallucinate in medical data. Early in development, the system would sometimes "guess" a drug dosage if it wasn't clear in the text, or confidently invent a minor interaction just to give a response.

**How we solved it:** We engineered strict "escape hatches" and deep clinical personas into the CrewAI backstories. 
* We gave the Pharmacist the explicit instruction: *"If information is ambiguous, flag it — do NOT guess."*
* We instructed the Auditor: *"If no interactions are found, explicitly confirm safety with reasoning. NEVER dismiss a potential interaction without explicit reasoning."*
By combining near-zero temperature settings with these uncompromising constraints, we successfully locked the models into a deterministic, factual state.

## 7. What's Next for Med-Audit-Swarm
Our next steps for moving this prototype toward production include:
* **Live API Fact-Checking:** Integrating the **NIH RxNav API** directly into the Swarm so agents can dynamically query a definitive, real-world database of known drug interactions instead of relying solely on the model's training weights.
* **Senior Reviewer Agent:** Adding a third agent to the Swarm—a "Chief Medical Officer"—whose sole job is to review the Auditor's work before it ever reaches the physician, adding one final layer of hallucination-catching safety.
* **On-Premise Deployment Integration:** Packaging the entire vLLM AMD hardware stack and Streamlit UI into an enterprise Docker container for fully localized, HIPAA-compliant hospital deployment.
