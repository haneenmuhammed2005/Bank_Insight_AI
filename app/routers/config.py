"""Configuration management endpoints"""
from fastapi import APIRouter, Depends
from app.core.auth import verify_api_key
from app.models.schemas import ClientConfig, Domain

router = APIRouter()

# Pre-built domain configurations
DOMAIN_PRESETS = {
    "banking": ClientConfig(
        client_id="banking_preset",
        domain=Domain.banking,
        products=["savings_account", "current_account", "credit_card", "personal_loan",
                  "home_loan", "fixed_deposit", "mutual_fund", "insurance"],
        compliance_rules={
            "pii_protection": "Never repeat customer PAN, Aadhaar, or account numbers",
            "recording_disclosure": "Inform customer this call is recorded for quality purposes",
            "refund_policy": "Refunds above INR 10,000 require supervisor approval",
            "kyc_compliance": "Identity verification mandatory for account modifications",
            "rbi_guidelines": "Follow RBI consumer protection guidelines",
            "dispute_sla": "Unauthorized transaction disputes must be acknowledged within 3 business days"
        },
        risk_keywords=["fraud", "unauthorized", "stolen", "dispute", "illegal",
                       "sue", "lawyer", "media", "rbi", "complaint", "cybercrime",
                       "phishing", "otp", "hacked"],
        escalation_triggers=["very angry", "threatening legal", "media complaint", "regulator"],
        sla_response_minutes=5,
        language_support=["en", "hi", "ar", "ta", "te", "kn", "mr", "gu", "bn"]
    ),
    "telecom": ClientConfig(
        client_id="telecom_preset",
        domain=Domain.telecom,
        products=["prepaid", "postpaid", "broadband", "fiber", "roaming", "data_pack", "recharge"],
        compliance_rules={
            "do_not_disturb": "Respect DND registry — no unsolicited promotional calls",
            "trai_guidelines": "Comply with TRAI consumer protection norms",
            "billing_dispute": "Billing disputes to be resolved within 30 days",
            "service_restoration": "Service disconnection complaints prioritized"
        },
        risk_keywords=["disconnected", "no signal", "overcharged", "trai", "complaint",
                       "refund", "cheating", "fraud", "no internet"],
        escalation_triggers=["service down for days", "legal action", "trai complaint"],
        sla_response_minutes=3,
        language_support=["en", "hi", "ta", "te", "kn", "ml"]
    ),
    "customer_support": ClientConfig(
        client_id="support_preset",
        domain=Domain.customer_support,
        products=["general_support", "returns", "refunds", "orders", "warranty"],
        compliance_rules={
            "consumer_protection": "Follow consumer protection act guidelines",
            "return_policy": "Returns accepted within 30 days of purchase",
            "refund_timeline": "Refunds processed within 7-10 business days"
        },
        risk_keywords=["defective", "broken", "fraud", "never received", "wrong item",
                       "consumer court", "social media", "review"],
        escalation_triggers=["legal action", "consumer court", "social media post"],
        sla_response_minutes=2,
        language_support=["en", "hi", "ar"]
    )
}


@router.get("/config/presets", summary="Get available domain configuration presets")
async def get_presets(client_id: str = Depends(verify_api_key)):
    """Returns available configuration presets for different domains."""
    return {
        "available_presets": list(DOMAIN_PRESETS.keys()),
        "description": "Use these as client_config in your analyze requests"
    }


@router.get("/config/presets/{domain}", summary="Get a specific domain preset configuration")
async def get_preset(domain: str, client_id: str = Depends(verify_api_key)):
    """Returns the full configuration for a specific domain preset."""
    if domain not in DOMAIN_PRESETS:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=404,
            detail=f"Preset '{domain}' not found. Available: {list(DOMAIN_PRESETS.keys())}"
        )
    return DOMAIN_PRESETS[domain]


@router.get("/config/schema", summary="Get the ClientConfig JSON schema")
async def get_config_schema(client_id: str = Depends(verify_api_key)):
    """Returns the JSON schema for ClientConfig — use this to build custom configurations."""
    return ClientConfig.model_json_schema()
