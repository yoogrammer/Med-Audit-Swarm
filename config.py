"""
config.py — Central configuration for Med-Audit-Swarm.
Loads environment variables and exposes the LLM instance
connected to the AMD Instinct MI300X via vLLM.
"""

import os
from dotenv import load_dotenv
from crewai import LLM

load_dotenv()

# ── AMD Developer Cloud Endpoint ────────────────────────────
AMD_BASE_URL = os.getenv("AMD_BASE_URL", "https://api.groq.com/openai/v1")
AMD_MODEL_NAME = os.getenv("AMD_MODEL_NAME", "llama-3.1-8b-instant")
AMD_API_KEY = os.getenv("AMD_API_KEY", os.getenv("GROQ_API_KEY", "EMPTY"))


def get_llm(temperature: float = 0.1, max_tokens: int = 800) -> LLM:
    """
    Returns a crewai.LLM instance.
    """
    return LLM(
        model=f"groq/{AMD_MODEL_NAME}",
        api_key=AMD_API_KEY,
        temperature=temperature,
        max_tokens=max_tokens,
    )
