"""
config.py — Central configuration for Med-Audit-Swarm.
Loads environment variables and exposes the LLM instance
connected to the AMD Instinct MI300X via vLLM.
"""

import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

# ── AMD Developer Cloud Endpoint ────────────────────────────
AMD_BASE_URL = os.getenv("AMD_BASE_URL", "http://localhost:8000/v1")
AMD_MODEL_NAME = os.getenv("AMD_MODEL_NAME", "Qwen/Qwen2.5-72B-Instruct")
AMD_API_KEY = os.getenv("AMD_API_KEY", "EMPTY")


def get_llm(temperature: float = 0.1, max_tokens: int = 4096) -> ChatOpenAI:
    """
    Returns a ChatOpenAI instance pointed at the vLLM server
    running on AMD Instinct MI300X hardware.

    Uses OpenAI-compatible API so CrewAI agents work seamlessly.
    """
    return ChatOpenAI(
        model=AMD_MODEL_NAME,
        base_url=AMD_BASE_URL,
        api_key=AMD_API_KEY,
        temperature=temperature,
        max_tokens=max_tokens,
    )
