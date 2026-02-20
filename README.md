# 🏦 Transight — Multimodal Conversation Intelligence API

> Built for the Transight Hackathon | Team: **Kripa, Haneen & Krishnendu**

A backend-only, API-driven system that analyzes customer conversations (voice or text, any language) and returns structured enterprise-grade insights — powered by Ollama (local LLM) and OpenAI Whisper.

---

## 🚀 Quick Start

### 1. Prerequisites

```bash
# Install Ollama (https://ollama.com)
curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama3          # Main analysis model
ollama pull mistral         # Alternative model

# Install Whisper for audio transcription
pip install openai-whisper

# Install Python dependencies
pip install -r requirements.txt
```

### 2. Run the Server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Test It

```bash
# Health check
curl http://localhost:8000/health

# Check Ollama connection
curl http://localhost:8000/health/ollama

# Analyze a banking conversation
curl -X POST http://localhost:8000/api/v1/analyze/text \
  -H "Content-Type: application/json" \
  -H "X-API-Key: transight-demo-key-2024" \
  -d @sample_data/sample_request_banking.json
```

Open **http://localhost:8000/docs** for the full interactive API documentation.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    CLIENT APPLICATION                    │
│             (Mobile App / Web App / CRM)                │
└────────────────────────┬────────────────────────────────┘
                         │  HTTPS REST API
                         ▼
┌─────────────────────────────────────────────────────────┐
│                  FASTAPI BACKEND                         │
│  ┌──────────────────────────────────────────────────┐   │
│  │             API LAYER (Routers)                   │   │
│  │  /analyze/text  /analyze/audio  /analyze/batch   │   │
│  │  /config/presets  /health                        │   │
│  └───────────────────┬──────────────────────────────┘   │
│                      │                                   │
│  ┌───────────────────▼──────────────────────────────┐   │
│  │          ANALYSIS SERVICE                         │   │
│  │  Input Handling → Transcription → LLM Analysis   │   │
│  │  Response Parsing → Schema Validation             │   │
│  └───────────────────┬──────────────────────────────┘   │
│                      │                                   │
│  ┌───────────────────▼──────────────────────────────┐   │
│  │          OLLAMA CLIENT                            │   │
│  │  Text Analysis (llama3/mistral)                  │   │
│  │  Audio Transcription (Whisper)                   │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Service health check |
| GET | `/health/ollama` | Ollama connectivity check |
| POST | `/api/v1/analyze/text` | Analyze text transcript |
| POST | `/api/v1/analyze/audio` | Analyze audio recording |
| POST | `/api/v1/analyze/batch` | Batch analyze (up to 10) |
| GET | `/api/v1/config/presets` | List domain presets |
| GET | `/api/v1/config/presets/{domain}` | Get preset config |
| GET | `/api/v1/config/schema` | Client config JSON schema |

### Authentication
All endpoints require `X-API-Key` header.

**Demo API Keys:**
- `transight-demo-key-2024` (demo client)
- `transight-bank-key-2024` (banking client)
- `transight-dev-key-2024` (development)

---

## 🧠 AI Usage Approach

### Model: Ollama (Local LLM)
- **Primary model**: `llama3` (best quality)
- **Alternative**: `mistral`, `llama2`, `phi3`
- Runs entirely **locally** — no cloud dependencies, no data leaves your machine

### Prompt Engineering Strategy
The system uses a **structured prompt with JSON schema enforcement**:
1. System prompt establishes the analyst role
2. Client configuration is injected as context
3. The model is asked to return a specific JSON structure
4. Response is parsed and validated against Pydantic schemas
5. Graceful fallback if JSON parsing fails

### Audio: Whisper
- OpenAI Whisper runs locally for audio transcription
- Supports 99+ languages with automatic language detection
- Transcript is then fed into the LLM pipeline

### Multilingual Support
- Language auto-detected by Whisper (audio) or LLM (text)
- LLM analyzes conversations in any language
- Output insights always returned in English for enterprise consumption

---

## ⚙️ Configuration

### Client Config (JSON)
```json
{
  "client_id": "my_bank",
  "domain": "banking",
  "products": ["savings_account", "credit_card", "loans"],
  "compliance_rules": {
    "pii_protection": "Never repeat account numbers",
    "fraud_escalation": "Escalate fraud cases in 30 min"
  },
  "risk_keywords": ["fraud", "unauthorized", "stolen", "cybercrime"],
  "escalation_triggers": ["threatening legal action", "media complaint"],
  "sla_response_minutes": 5,
  "language_support": ["en", "hi", "ar", "ta"]
}
```

### Domain Presets Available
- `banking` — Full banking compliance (RBI guidelines, fraud, KYC)
- `telecom` — Telecom focus (TRAI, billing disputes, network issues)
- `customer_support` — E-commerce/retail support (returns, refunds)

### Environment Variables
```bash
OLLAMA_BASE_URL=http://localhost:11434   # Ollama server URL
OLLAMA_MODEL=llama3                     # Model for analysis
OLLAMA_VISION_MODEL=llava               # Vision model (future use)
```

---

## 📊 Output Structure

```json
{
  "conversation_id": "BANK-001",
  "analyzed_at": "2024-01-15T10:30:00",
  "input_type": "text | audio",
  "summary": "Customer reported unauthorized transaction...",
  "detected_language": "Hindi-English (Hinglish)",
  "languages_detected": ["Hindi", "English"],
  "sentiment": {
    "overall": "negative",
    "score": -0.7,
    "emotion": "frustrated",
    "customer_sentiment": "negative",
    "agent_sentiment": "professional"
  },
  "intent": {
    "primary": "Report unauthorized transaction",
    "secondary": ["Request refund"],
    "category": "dispute"
  },
  "key_topics": ["unauthorized transaction", "fraud", "cyber crime"],
  "entities": {
    "products_mentioned": ["savings account"],
    "amounts_mentioned": ["15,000 rupees"],
    "account_types": ["savings"],
    "locations": []
  },
  "compliance": {
    "violations_detected": [],
    "risk_level": "high",
    "flags": ["Potential fraud - escalate immediately"],
    "regulatory_concerns": ["RBI fraud reporting may be required"]
  },
  "agent_performance": {
    "score": 82,
    "greeting_score": 90,
    "resolution_score": 75,
    "empathy_score": 85,
    "compliance_score": 80,
    "strengths": ["Proper disclosure", "Empathetic response"],
    "areas_of_improvement": ["Could have offered fraud protection tips proactively"]
  },
  "call_outcome": {
    "status": "escalated",
    "resolution_provided": false,
    "follow_up_required": true,
    "follow_up_actions": ["Block card", "Initiate dispute", "File fraud report"]
  },
  "risk_score": {
    "score": 78,
    "level": "high",
    "factors": ["Unauthorized transaction", "Threat to approach cyber crime"]
  },
  "timeline": [
    {"segment": "opening", "sentiment": "neutral", "key_event": "Call initiated, identity verified"},
    {"segment": "middle", "sentiment": "negative", "key_event": "Fraud reported, customer frustrated"},
    {"segment": "closing", "sentiment": "neutral", "key_event": "Dispute initiated, reference given"}
  ],
  "processing_time_ms": 2340,
  "model_used": "llama3",
  "client_id": "horizon_bank"
}
```

---

## 🗂️ Project Structure

```
transight/
├── app/
│   ├── main.py                  # FastAPI app entry point
│   ├── core/
│   │   ├── auth.py              # API key authentication
│   │   └── ollama_client.py     # Ollama + Whisper client
│   ├── models/
│   │   └── schemas.py           # Pydantic request/response models
│   ├── routers/
│   │   ├── analyze.py           # Analysis endpoints
│   │   ├── config.py            # Configuration endpoints
│   │   └── health.py            # Health check endpoints
│   └── services/
│       └── analysis_service.py  # Business logic orchestration
├── sample_data/
│   ├── sample_conversations.md  # Test conversation transcripts
│   └── sample_request_banking.json
├── tests/
│   └── test_api.py
├── requirements.txt
└── README.md
```

---

## ✅ Feature Checklist

| Feature | Status |
|---------|--------|
| Text conversation analysis | ✅ |
| Audio file analysis | ✅ (requires Whisper) |
| Auto language detection | ✅ |
| Conversation summary | ✅ |
| Sentiment analysis | ✅ |
| Intent detection | ✅ |
| Entity extraction | ✅ |
| Compliance violation detection | ✅ |
| Agent performance scoring | ✅ |
| Call outcome classification | ✅ |
| Risk score generation | ✅ |
| Timeline sentiment tracking | ✅ |
| Configurable client context | ✅ |
| Domain presets (Banking/Telecom) | ✅ |
| API key authentication | ✅ |
| Batch analysis | ✅ |
| OpenAPI documentation | ✅ |
| Multiple speaker handling | ✅ |

---

## 🚧 Limitations & Future Improvements

### Current Limitations
- LLM response quality depends on Ollama model size and quality
- Audio transcription requires Whisper installed separately  
- No persistent storage (stateless API)
- Batch processing is sequential (not parallel)

### Future Improvements
- [ ] Real-time streaming analysis for live calls
- [ ] Database integration (PostgreSQL) for conversation history
- [ ] Async parallel batch processing
- [ ] Dashboard with analytics aggregation
- [ ] Fine-tuned model for banking domain
- [ ] Webhook notifications for high-risk conversations
- [ ] Speaker diarization (identify individual speakers from audio)
- [ ] Integration with CRM systems (Salesforce, Zendesk)

---

## 👥 Team

- **Kripa** — 
- **Haneen** — 
- **Krishnendu** — 

Built at **Transight Hackathon 2024** 🚀
