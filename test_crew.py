from config import get_llm
from crew import run_audit

print("Testing LLM directly...")
try:
    llm = get_llm()
    resp = llm.invoke("Say hello in 5 words")
    print(f"LLM Response: {resp.content}")
except Exception as e:
    print(f"LLM Error: {e}")

print("\nTesting Crew Pipeline...")
patient_text = """
Name: Test Patient
Medications:
1. Warfarin 5mg daily
2. Aspirin 81mg daily
Conditions: Atrial fibrillation
"""
try:
    result = run_audit(patient_text)
    print("Crew completed successfully.")
    print("Extraction:", result['extraction'][:200])
    print("Audit:", result['audit'][:200])
except Exception as e:
    print(f"Crew Error: {e}")
