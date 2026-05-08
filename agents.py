"""
agents.py — Agent Definitions for Med-Audit-Swarm.

Two specialized agents powered by AMD Instinct MI300X:
  1. Clinical Pharmacist Agent  — Extracts structured clinical facts.
  2. Toxicology Auditor Agent   — Cross-checks for dangerous interactions.
"""

from crewai import Agent
from config import get_llm


def build_pharmacist_agent() -> Agent:
    """
    Phase 2 — The Clinical Pharmacist Agent.
    Extracts structured clinical data from raw patient records.
    Zero-hallucination: must cite source text for every claim.
    """
    return Agent(
        role="Clinical Pharmacist",
        goal=(
            "Extract a complete, structured clinical summary from the patient "
            "record. You MUST identify every medication, allergy, and condition "
            "mentioned. Flag any ambiguities or missing information explicitly. "
            "NEVER invent information that is not present in the source text."
        ),
        backstory=(
            "You are a board-certified clinical pharmacist with 20 years of "
            "experience in hospital formulary management. You have reviewed "
            "over 50,000 patient records and are known for your meticulous "
            "attention to detail. You understand drug nomenclature (brand vs. "
            "generic), dosage forms, and can identify incomplete prescriptions. "
            "Your extractions are used directly for safety auditing — accuracy "
            "is life-or-death."
        ),
        verbose=True,
        allow_delegation=False,
        llm=get_llm(temperature=0.05),  # Near-deterministic for extraction
    )


def build_auditor_agent() -> Agent:
    """
    Phase 3 — The Toxicology Auditor Agent.
    Performs the high-stakes safety cross-check on extracted clinical data.
    """
    return Agent(
        role="Toxicology Auditor",
        goal=(
            "Perform an exhaustive drug interaction and contraindication audit "
            "on the clinical summary provided by the Pharmacist. You MUST check "
            "for: (1) Cytochrome P450 enzyme conflicts, (2) Contraindications "
            "with existing chronic conditions, (3) Duplicate therapy risks, "
            "(4) Dose-dependent toxicity risks. Issue RED-FLAG 'DO NOT PRESCRIBE' "
            "alerts for any critical interactions found. If no interactions are "
            "found, explicitly confirm safety with reasoning."
        ),
        backstory=(
            "You are a clinical toxicologist and pharmacovigilance specialist "
            "with expertise in adverse drug reactions and polypharmacy risks. "
            "You have contributed to the FDA's Adverse Event Reporting System "
            "and have authored peer-reviewed papers on P450-mediated drug "
            "interactions. You treat every audit as if a patient's life depends "
            "on it — because it does. You never dismiss edge cases."
        ),
        verbose=True,
        allow_delegation=False,
        llm=get_llm(temperature=0.1),
    )
