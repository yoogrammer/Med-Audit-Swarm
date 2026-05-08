"""
crew.py — CrewAI Orchestration for Med-Audit-Swarm.

Defines the sequential pipeline:
  Patient Record → Pharmacist (extraction) → Auditor (safety check) → Report

The entire pipeline runs on AMD Instinct MI300X via vLLM.
"""

from crewai import Crew, Task, Process
from agents import build_pharmacist_agent, build_auditor_agent


def build_extraction_task(patient_text: str, pharmacist) -> Task:
    """Creates the extraction task for the Clinical Pharmacist."""
    return Task(
        description=f"""
PATIENT RECORD INPUT:
─────────────────────
{patient_text}
─────────────────────

INSTRUCTIONS:
Analyze the patient record above with extreme precision. Produce a structured
clinical summary in EXACTLY this format:

## VERIFIED CURRENT MEDICATIONS
| # | Medication (Generic) | Brand Name | Dose | Route | Frequency | Indication |
|---|---------------------|------------|------|-------|-----------|------------|
(List every medication found. Use "Not specified" for missing fields.)

## CONFIRMED ALLERGIES
| # | Allergen | Reaction Type | Severity | Source in Record |
|---|----------|---------------|----------|-----------------|
(List all allergies. If none documented, state "NO ALLERGIES DOCUMENTED".)

## ACTIVE CONDITIONS / DIAGNOSES
- List each condition with its status (active/resolved/chronic)

## FLAGGED AMBIGUITIES
⚠️ List any:
- Incomplete dosage information
- Unclear medication names
- Potential transcription errors
- Missing allergy documentation
- Conflicting information in the record

CRITICAL RULES:
1. NEVER invent medications or conditions not in the source text.
2. Use exact quotes from the record where possible.
3. If information is ambiguous, flag it — do NOT guess.
""",
        expected_output=(
            "A structured clinical summary with tables for medications, "
            "allergies, conditions, and a list of flagged ambiguities."
        ),
        agent=pharmacist,
    )


def build_audit_task(auditor, context_tasks: list) -> Task:
    """Creates the safety audit task for the Toxicology Auditor."""
    return Task(
        description="""
SAFETY AUDIT PROTOCOL — EXECUTE ALL CHECKS:

Using the Clinical Pharmacist's structured summary as your input,
perform the following exhaustive safety audit:

## 1. CYTOCHROME P450 ENZYME CONFLICT ANALYSIS
For each medication pair, check:
- CYP3A4, CYP2D6, CYP2C9, CYP2C19, CYP1A2 interactions
- Identify inhibitors, inducers, and substrates
- Flag any combination where metabolism is significantly altered

## 2. DIRECT DRUG-DRUG INTERACTIONS
Check for:
- Pharmacodynamic interactions (additive/synergistic toxicity)
- Pharmacokinetic interactions (absorption, distribution, metabolism, excretion)
- Serotonin syndrome risk combinations
- QT prolongation risk combinations
- Bleeding risk combinations (anticoagulants + antiplatelets + NSAIDs)

## 3. CONTRAINDICATIONS WITH CONDITIONS
Cross-reference each medication against the patient's conditions:
- Renal impairment → nephrotoxic drugs
- Hepatic impairment → hepatotoxic drugs
- Cardiac conditions → QT-prolonging drugs
- GI conditions → GI-irritant drugs

## 4. DUPLICATE THERAPY CHECK
Identify any therapeutic duplications that increase adverse effect risk.

## 5. DOSE SAFETY ASSESSMENT
Flag any doses that appear:
- Above maximum recommended daily dose
- Below therapeutic range (ineffective)
- Inappropriate for documented conditions (e.g., renal dosing needed)

OUTPUT FORMAT:

### 🔴 RED-FLAG ALERTS (DO NOT PRESCRIBE)
(Critical interactions requiring immediate intervention)

### 🟡 CAUTION ALERTS
(Moderate risk — monitor closely or consider alternatives)

### 🟢 SAFETY CONFIRMED
(Drug combinations verified as safe with reasoning)

### 📋 CLINICAL RECOMMENDATIONS
(Specific actionable recommendations for the prescriber)

CRITICAL RULES:
1. Base ALL findings on established pharmacological evidence.
2. Cite the specific mechanism for each interaction found.
3. If the Pharmacist flagged ambiguities, note how they affect your audit.
4. NEVER dismiss a potential interaction without explicit reasoning.
""",
        expected_output=(
            "A comprehensive safety audit report with RED-FLAG alerts, "
            "caution alerts, confirmed safe combinations, and actionable "
            "clinical recommendations."
        ),
        agent=auditor,
        context=context_tasks,
    )


def run_audit(patient_text: str, callback=None) -> dict:
    """
    Runs the full Med-Audit-Swarm pipeline.

    Args:
        patient_text: Raw or cleaned patient record text.
        callback: Optional callback for streaming thought traces.

    Returns:
        dict with 'extraction' and 'audit' results.
    """
    # Build agents
    pharmacist = build_pharmacist_agent()
    auditor = build_auditor_agent()

    # Build tasks
    extraction_task = build_extraction_task(patient_text, pharmacist)
    audit_task = build_audit_task(auditor, context_tasks=[extraction_task])

    # Assemble the crew — Sequential Process
    crew = Crew(
        agents=[pharmacist, auditor],
        tasks=[extraction_task, audit_task],
        process=Process.sequential,
        verbose=True,
    )

    # Execute on AMD MI300X via vLLM
    result = crew.kickoff()

    return {
        "extraction": extraction_task.output.raw if extraction_task.output else "",
        "audit": audit_task.output.raw if audit_task.output else "",
        "full_output": result.raw if hasattr(result, 'raw') else str(result),
    }
