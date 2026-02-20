"""Pydantic models for request and response schemas"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime


# ─── Enums ───────────────────────────────────────────────────────────────────

class Domain(str, Enum):
    banking = "banking"
    telecom = "telecom"
    customer_support = "customer_support"

class SentimentLabel(str, Enum):
    positive = "positive"
    neutral = "neutral"
    negative = "negative"

class RiskLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"

class CallOutcome(str, Enum):
    resolved = "resolved"
    escalated = "escalated"
    dropped = "dropped"
    callback_scheduled = "callback_scheduled"
    unresolved = "unresolved"


# ─── Client Configuration ────────────────────────────────────────────────────

class ComplianceRule(BaseModel):
    rule_id: str
    description: str
    keywords: List[str]
    severity: RiskLevel = RiskLevel.medium

class ClientConfig(BaseModel):
    client_id: str = "default"
    domain: Domain = Domain.banking
    products: List[str] = Field(default=["savings_account", "credit_card", "loans"])
    compliance_rules: Dict[str, Any] = Field(default={
        "pii_protection": "Never repeat customer PAN/account number",
        "recording_disclosure": "Must inform customer of call recording",
        "refund_policy": "Refunds > 10000 require supervisor approval",
        "kyc_required": "Identity verification required for account changes"
    })
    risk_keywords: List[str] = Field(default=[
        "fraud", "unauthorized", "stolen", "dispute", "illegal",
        "sue", "lawyer", "media", "regulator", "rbi", "complaint"
    ])
    escalation_triggers: List[str] = Field(default=[
        "very angry", "threatening", "legal action", "not resolved"
    ])
    sla_response_minutes: int = 5
    language_support: List[str] = Field(default=["en", "hi", "ar", "ta", "te"])


# ─── Input Models ────────────────────────────────────────────────────────────

class TextAnalysisRequest(BaseModel):
    transcript: str = Field(..., description="The conversation text to analyze")
    conversation_id: Optional[str] = Field(None, description="Unique ID for the conversation")
    client_config: Optional[ClientConfig] = None
    speakers: Optional[Dict[str, str]] = Field(
        default={"Agent": "agent", "Customer": "customer"},
        description="Map speaker labels to roles"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "transcript": "Agent: Thank you for calling XYZ Bank. How can I help you?\nCustomer: I noticed an unauthorized transaction of 5000 rupees on my account!\nAgent: I understand your concern. Let me check that for you.",
                "conversation_id": "CALL-2024-001",
                "client_config": {
                    "client_id": "xyz_bank",
                    "domain": "banking",
                    "products": ["savings_account", "credit_card"]
                }
            }
        }


# ─── Response Models ─────────────────────────────────────────────────────────

class SentimentDetail(BaseModel):
    overall: SentimentLabel
    score: float = Field(description="-1.0 (very negative) to 1.0 (very positive)")
    emotion: str
    customer_sentiment: SentimentLabel
    agent_sentiment: str

class IntentDetail(BaseModel):
    primary: str
    secondary: List[str] = []
    category: str

class EntityDetail(BaseModel):
    products_mentioned: List[str] = []
    amounts_mentioned: List[str] = []
    account_types: List[str] = []
    locations: List[str] = []

class ComplianceDetail(BaseModel):
    violations_detected: List[str] = []
    risk_level: RiskLevel
    flags: List[str] = []
    regulatory_concerns: List[str] = []

class AgentPerformance(BaseModel):
    score: int = Field(description="0-100 agent quality score")
    greeting_score: int
    resolution_score: int
    empathy_score: int
    compliance_score: int
    areas_of_improvement: List[str] = []
    strengths: List[str] = []

class CallOutcomeDetail(BaseModel):
    status: CallOutcome
    resolution_provided: bool
    follow_up_required: bool
    follow_up_actions: List[str] = []

class RiskScoreDetail(BaseModel):
    score: int = Field(description="0-100 risk score")
    level: RiskLevel
    factors: List[str] = []

class TimelineSegment(BaseModel):
    segment: str
    sentiment: str
    key_event: str

class ConversationAnalysisResponse(BaseModel):
    conversation_id: str
    analyzed_at: datetime
    input_type: str = Field(description="text or audio")
    
    # Core insights
    summary: str
    detected_language: str
    languages_detected: List[str]
    sentiment: SentimentDetail
    intent: IntentDetail
    key_topics: List[str]
    entities: EntityDetail
    
    # Advanced analysis
    compliance: ComplianceDetail
    agent_performance: AgentPerformance
    call_outcome: CallOutcomeDetail
    risk_score: RiskScoreDetail
    
    # Timeline
    timeline: List[TimelineSegment] = []
    
    # Meta
    processing_time_ms: int
    model_used: str
    client_id: str

    class Config:
        json_schema_extra = {
            "example": {
                "conversation_id": "CALL-2024-001",
                "analyzed_at": "2024-01-15T10:30:00",
                "input_type": "text",
                "summary": "Customer reported an unauthorized transaction of 5000 rupees. Agent acknowledged the issue and initiated a dispute process.",
                "detected_language": "English",
                "languages_detected": ["English"],
                "sentiment": {
                    "overall": "negative",
                    "score": -0.6,
                    "emotion": "frustrated",
                    "customer_sentiment": "negative",
                    "agent_sentiment": "professional"
                },
                "intent": {
                    "primary": "Report unauthorized transaction",
                    "secondary": ["Request dispute resolution"],
                    "category": "dispute"
                },
                "key_topics": ["unauthorized transaction", "fraud", "account security"],
                "entities": {
                    "products_mentioned": ["savings account"],
                    "amounts_mentioned": ["5000 rupees"],
                    "account_types": ["savings"],
                    "locations": []
                },
                "compliance": {
                    "violations_detected": [],
                    "risk_level": "high",
                    "flags": ["Potential fraud case - requires immediate escalation"],
                    "regulatory_concerns": ["RBI fraud reporting may be required"]
                },
                "agent_performance": {
                    "score": 78,
                    "greeting_score": 90,
                    "resolution_score": 70,
                    "empathy_score": 80,
                    "compliance_score": 75,
                    "areas_of_improvement": ["Could offer proactive fraud protection tips"],
                    "strengths": ["Professional greeting", "Acknowledged customer concern"]
                },
                "call_outcome": {
                    "status": "escalated",
                    "resolution_provided": False,
                    "follow_up_required": True,
                    "follow_up_actions": ["Initiate chargeback process", "Block card", "File fraud report"]
                },
                "risk_score": {
                    "score": 75,
                    "level": "high",
                    "factors": ["Unauthorized transaction", "Possible fraud"]
                },
                "timeline": [
                    {"segment": "opening", "sentiment": "neutral", "key_event": "Customer greeted, issue stated"},
                    {"segment": "middle", "sentiment": "negative", "key_event": "Transaction dispute raised"},
                    {"segment": "closing", "sentiment": "neutral", "key_event": "Dispute process initiated"}
                ],
                "processing_time_ms": 2340,
                "model_used": "llama3",
                "client_id": "xyz_bank"
            }
        }


class ErrorResponse(BaseModel):
    error: str
    detail: str
    conversation_id: Optional[str] = None
