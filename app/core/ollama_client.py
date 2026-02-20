"""
Ollama client for local LLM inference.
Uses llama3 / mistral for text analysis and whisper for audio transcription.
"""
import httpx
import json
import base64
import subprocess
import tempfile
import os
from typing import Optional

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "llama3")
VISION_MODEL = os.getenv("OLLAMA_VISION_MODEL", "llava")


async def call_ollama(prompt: str, model: str = DEFAULT_MODEL, system: str = "") -> str:
    """Call Ollama chat API and return response text."""
    payload = {
        "model": model,
        "messages": [],
        "stream": False,
        "options": {"temperature": 0.1, "top_p": 0.9}
    }
    if system:
        payload["messages"].append({"role": "system", "content": system})
    payload["messages"].append({"role": "user", "content": prompt})

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(f"{OLLAMA_BASE_URL}/api/chat", json=payload)
        response.raise_for_status()
        data = response.json()
        return data["message"]["content"]


async def transcribe_audio(audio_bytes: bytes, filename: str) -> str:
    """
    Transcribe audio using whisper (via ollama or subprocess).
    Falls back to a placeholder if whisper not available.
    """
    # Save audio to temp file
    suffix = os.path.splitext(filename)[1] or ".wav"
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    try:
        # Try whisper CLI first (most common local setup)
        result = subprocess.run(
            ["whisper", tmp_path, "--output_format", "txt", "--output_dir", "/tmp"],
            capture_output=True, text=True, timeout=120
        )
        if result.returncode == 0:
            txt_path = f"/tmp/{os.path.splitext(os.path.basename(tmp_path))[0]}.txt"
            if os.path.exists(txt_path):
                with open(txt_path) as f:
                    transcript = f.read().strip()
                os.unlink(txt_path)
                return transcript
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)

    # Fallback: return a note that transcription service is unavailable
    raise RuntimeError(
        "Audio transcription requires OpenAI Whisper CLI. "
        "Install with: pip install openai-whisper. "
        "Alternatively, send the pre-transcribed text directly."
    )


async def analyze_with_ollama(transcript: str, client_config: dict, analysis_type: str) -> dict:
    """
    Send conversation transcript to Ollama for structured analysis.
    Returns parsed JSON dict.
    """
    system_prompt = """You are an expert conversation intelligence analyst for enterprise banking.
You analyze customer service conversations and extract structured insights.
You MUST respond with valid JSON only. No markdown, no explanation, just JSON."""

    config_context = f"""
Client Configuration:
- Business Domain: {client_config.get('domain', 'banking')}
- Products/Services: {', '.join(client_config.get('products', ['general']))}
- Compliance Rules: {json.dumps(client_config.get('compliance_rules', {}))}
- Risk Keywords: {', '.join(client_config.get('risk_keywords', []))}
- SLA Target: {client_config.get('sla_response_minutes', 5)} minutes
"""

    if analysis_type == "full":
        prompt = f"""Analyze this customer service conversation and return a JSON object.

{config_context}

CONVERSATION:
{transcript}

Return this exact JSON structure (fill in real values):
{{
  "summary": "2-3 sentence summary of the conversation",
  "detected_language": "English",
  "languages_detected": ["English"],
  "sentiment": {{
    "overall": "negative|neutral|positive",
    "score": 0.0,
    "emotion": "frustrated|neutral|satisfied|angry|confused",
    "customer_sentiment": "negative|neutral|positive",
    "agent_sentiment": "professional|empathetic|neutral"
  }},
  "intent": {{
    "primary": "main customer intent",
    "secondary": ["other intent if any"],
    "category": "complaint|inquiry|transaction|dispute|escalation|feedback"
  }},
  "key_topics": ["topic1", "topic2"],
  "entities": {{
    "products_mentioned": [],
    "amounts_mentioned": [],
    "account_types": [],
    "locations": []
  }},
  "compliance": {{
    "violations_detected": [],
    "risk_level": "low|medium|high|critical",
    "flags": [],
    "regulatory_concerns": []
  }},
  "agent_performance": {{
    "score": 0,
    "greeting_score": 0,
    "resolution_score": 0,
    "empathy_score": 0,
    "compliance_score": 0,
    "areas_of_improvement": [],
    "strengths": []
  }},
  "call_outcome": {{
    "status": "resolved|escalated|dropped|callback_scheduled|unresolved",
    "resolution_provided": true,
    "follow_up_required": false,
    "follow_up_actions": []
  }},
  "risk_score": {{
    "score": 0,
    "level": "low|medium|high|critical",
    "factors": []
  }},
  "timeline": [
    {{"segment": "opening", "sentiment": "neutral", "key_event": "what happened"}},
    {{"segment": "middle", "sentiment": "neutral", "key_event": "what happened"}},
    {{"segment": "closing", "sentiment": "neutral", "key_event": "what happened"}}
  ]
}}"""
    else:
        prompt = f"Analyze: {transcript}\nConfig: {config_context}\nReturn JSON with summary and sentiment only."

    raw_response = await call_ollama(prompt, system=system_prompt)

    # Parse JSON from response
    try:
        # Strip any markdown code blocks if present
        cleaned = raw_response.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            cleaned = "\n".join(lines[1:-1])
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Try to extract JSON from response
        import re
        json_match = re.search(r'\{.*\}', raw_response, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        raise ValueError(f"Could not parse JSON from Ollama response: {raw_response[:200]}")
