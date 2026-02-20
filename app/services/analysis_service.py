"""
Core analysis service — orchestrates transcription + LLM analysis
"""
import time
import uuid
from datetime import datetime
from typing import Optional
import os

from app.core.ollama_client import analyze_with_ollama, transcribe_audio
from app.models.schemas import (
    ClientConfig, ConversationAnalysisResponse,
    SentimentDetail, IntentDetail, EntityDetail, ComplianceDetail,
    AgentPerformance, CallOutcomeDetail, RiskScoreDetail, TimelineSegment,
    SentimentLabel, RiskLevel, CallOutcome
)

DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "llama3")


def _build_default_response(conversation_id: str, client_id: str, input_type: str, ms: int) -> dict:
    """Fallback response structure when LLM fails."""
    return {
        "conversation_id": conversation_id,
        "analyzed_at": datetime.utcnow(),
        "input_type": input_type,
        "summary": "Analysis could not be completed. Please check service connectivity.",
        "detected_language": "Unknown",
        "languages_detected": ["Unknown"],
        "sentiment": {"overall": "neutral", "score": 0.0, "emotion": "neutral",
                      "customer_sentiment": "neutral", "agent_sentiment": "neutral"},
        "intent": {"primary": "Unknown", "secondary": [], "category": "inquiry"},
        "key_topics": [],
        "entities": {"products_mentioned": [], "amounts_mentioned": [], "account_types": [], "locations": []},
        "compliance": {"violations_detected": [], "risk_level": "low", "flags": [], "regulatory_concerns": []},
        "agent_performance": {"score": 0, "greeting_score": 0, "resolution_score": 0,
                              "empathy_score": 0, "compliance_score": 0,
                              "areas_of_improvement": [], "strengths": []},
        "call_outcome": {"status": "unresolved", "resolution_provided": False,
                         "follow_up_required": True, "follow_up_actions": []},
        "risk_score": {"score": 0, "level": "low", "factors": []},
        "timeline": [],
        "processing_time_ms": ms,
        "model_used": DEFAULT_MODEL,
        "client_id": client_id
    }


def _safe_enum(enum_class, value, default):
    try:
        return enum_class(value)
    except (ValueError, KeyError):
        return default


async def analyze_text(
    transcript: str,
    client_config: ClientConfig,
    conversation_id: Optional[str] = None,
    client_id: str = "default"
) -> ConversationAnalysisResponse:
    """Analyze a text transcript and return structured insights."""
    
    start = time.time()
    conversation_id = conversation_id or f"CONV-{uuid.uuid4().hex[:8].upper()}"
    
    config_dict = client_config.dict()
    
    try:
        raw = await analyze_with_ollama(transcript, config_dict, "full")
    except Exception as e:
        ms = int((time.time() - start) * 1000)
        data = _build_default_response(conversation_id, client_id, "text", ms)
        data["summary"] = f"LLM analysis error: {str(e)}"
        return ConversationAnalysisResponse(**data)

    ms = int((time.time() - start) * 1000)

    # ── Parse sentiment ──
    sent_raw = raw.get("sentiment", {})
    sentiment = SentimentDetail(
        overall=_safe_enum(SentimentLabel, sent_raw.get("overall", "neutral"), SentimentLabel.neutral),
        score=float(sent_raw.get("score", 0.0)),
        emotion=sent_raw.get("emotion", "neutral"),
        customer_sentiment=_safe_enum(SentimentLabel, sent_raw.get("customer_sentiment", "neutral"), SentimentLabel.neutral),
        agent_sentiment=sent_raw.get("agent_sentiment", "professional")
    )

    # ── Parse intent ──
    intent_raw = raw.get("intent", {})
    intent = IntentDetail(
        primary=intent_raw.get("primary", "General inquiry"),
        secondary=intent_raw.get("secondary", []),
        category=intent_raw.get("category", "inquiry")
    )

    # ── Parse entities ──
    ent_raw = raw.get("entities", {})
    entities = EntityDetail(
        products_mentioned=ent_raw.get("products_mentioned", []),
        amounts_mentioned=ent_raw.get("amounts_mentioned", []),
        account_types=ent_raw.get("account_types", []),
        locations=ent_raw.get("locations", [])
    )

    # ── Parse compliance ──
    comp_raw = raw.get("compliance", {})
    compliance = ComplianceDetail(
        violations_detected=comp_raw.get("violations_detected", []),
        risk_level=_safe_enum(RiskLevel, comp_raw.get("risk_level", "low"), RiskLevel.low),
        flags=comp_raw.get("flags", []),
        regulatory_concerns=comp_raw.get("regulatory_concerns", [])
    )

    # ── Parse agent performance ──
    agent_raw = raw.get("agent_performance", {})
    agent_performance = AgentPerformance(
        score=int(agent_raw.get("score", 50)),
        greeting_score=int(agent_raw.get("greeting_score", 50)),
        resolution_score=int(agent_raw.get("resolution_score", 50)),
        empathy_score=int(agent_raw.get("empathy_score", 50)),
        compliance_score=int(agent_raw.get("compliance_score", 50)),
        areas_of_improvement=agent_raw.get("areas_of_improvement", []),
        strengths=agent_raw.get("strengths", [])
    )

    # ── Parse call outcome ──
    outcome_raw = raw.get("call_outcome", {})
    call_outcome = CallOutcomeDetail(
        status=_safe_enum(CallOutcome, outcome_raw.get("status", "unresolved"), CallOutcome.unresolved),
        resolution_provided=bool(outcome_raw.get("resolution_provided", False)),
        follow_up_required=bool(outcome_raw.get("follow_up_required", True)),
        follow_up_actions=outcome_raw.get("follow_up_actions", [])
    )

    # ── Parse risk score ──
    risk_raw = raw.get("risk_score", {})
    risk_score = RiskScoreDetail(
        score=int(risk_raw.get("score", 0)),
        level=_safe_enum(RiskLevel, risk_raw.get("level", "low"), RiskLevel.low),
        factors=risk_raw.get("factors", [])
    )

    # ── Parse timeline ──
    timeline = [
        TimelineSegment(
            segment=seg.get("segment", f"segment_{i}"),
            sentiment=seg.get("sentiment", "neutral"),
            key_event=seg.get("key_event", "")
        )
        for i, seg in enumerate(raw.get("timeline", []))
    ]

    return ConversationAnalysisResponse(
        conversation_id=conversation_id,
        analyzed_at=datetime.utcnow(),
        input_type="text",
        summary=raw.get("summary", "No summary available."),
        detected_language=raw.get("detected_language", "English"),
        languages_detected=raw.get("languages_detected", ["English"]),
        sentiment=sentiment,
        intent=intent,
        key_topics=raw.get("key_topics", []),
        entities=entities,
        compliance=compliance,
        agent_performance=agent_performance,
        call_outcome=call_outcome,
        risk_score=risk_score,
        timeline=timeline,
        processing_time_ms=ms,
        model_used=DEFAULT_MODEL,
        client_id=client_id
    )


async def analyze_audio(
    audio_bytes: bytes,
    filename: str,
    client_config: ClientConfig,
    conversation_id: Optional[str] = None,
    client_id: str = "default"
) -> ConversationAnalysisResponse:
    """Transcribe audio then analyze the transcript."""
    
    transcript = await transcribe_audio(audio_bytes, filename)
    
    result = await analyze_text(transcript, client_config, conversation_id, client_id)
    result.input_type = "audio"
    return result
