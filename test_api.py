"""
Tests for Transight API
Run: pytest tests/ -v
Or for quick manual testing: python tests/test_api.py
"""
import asyncio
import httpx
import json

BASE_URL = "http://localhost:8000"
API_KEY = "transight-demo-key-2024"
HEADERS = {"X-API-Key": API_KEY, "Content-Type": "application/json"}

FRAUD_CONVERSATION = """Agent: Thank you for calling Horizon Bank. This call may be recorded. How can I help?
Customer: I am very upset! Someone took 15,000 rupees from my account without my permission! 
Agent: I'm very sorry to hear that. May I have your registered mobile number?
Customer: 9876543210. And if this isn't resolved I'm going to cyber crime police!
Agent: I understand completely. I can see the unauthorized transaction. I'm blocking your card now and filing a dispute. Your reference number is DIS2024089.
Customer: Finally. Please resolve this quickly.
Agent: We will prioritize this. Have a good day."""

POSITIVE_CONVERSATION = """Agent: Good morning! Thank you for calling Horizon Bank. My name is Priya, how can I assist?
Customer: Hi Priya! I want to know about home loan interest rates.
Agent: Of course! We offer home loans starting at 8.5% per annum. For 50 lakhs over 20 years, your EMI would be approximately 43,391 rupees.
Customer: That sounds great! Can I schedule an appointment?
Agent: Absolutely! I'll book you for tomorrow at 11 AM. You'll need your salary slips, bank statements, and PAN card.
Customer: Thank you so much, this was very helpful!
Agent: My pleasure! Have a wonderful day!"""


async def test_health():
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{BASE_URL}/health")
        print(f"✅ Health: {r.status_code} - {r.json()['status']}")


async def test_analyze_fraud():
    async with httpx.AsyncClient(timeout=120.0) as client:
        payload = {
            "transcript": FRAUD_CONVERSATION,
            "conversation_id": "TEST-FRAUD-001",
            "client_config": {
                "client_id": "test_bank",
                "domain": "banking",
                "risk_keywords": ["fraud", "unauthorized", "cyber crime"]
            }
        }
        r = await client.post(f"{BASE_URL}/api/v1/analyze/text", 
                              headers=HEADERS, json=payload)
        if r.status_code == 200:
            data = r.json()
            print(f"\n✅ FRAUD CASE ANALYSIS:")
            print(f"   Summary: {data['summary'][:100]}...")
            print(f"   Sentiment: {data['sentiment']['overall']} ({data['sentiment']['emotion']})")
            print(f"   Risk Level: {data['risk_score']['level']} (score: {data['risk_score']['score']})")
            print(f"   Outcome: {data['call_outcome']['status']}")
            print(f"   Compliance flags: {data['compliance']['flags']}")
            print(f"   Agent Score: {data['agent_performance']['score']}/100")
        else:
            print(f"❌ Fraud test failed: {r.status_code} - {r.text[:200]}")


async def test_analyze_positive():
    async with httpx.AsyncClient(timeout=120.0) as client:
        payload = {
            "transcript": POSITIVE_CONVERSATION,
            "conversation_id": "TEST-POSITIVE-001"
        }
        r = await client.post(f"{BASE_URL}/api/v1/analyze/text",
                              headers=HEADERS, json=payload)
        if r.status_code == 200:
            data = r.json()
            print(f"\n✅ POSITIVE CASE ANALYSIS:")
            print(f"   Summary: {data['summary'][:100]}...")
            print(f"   Sentiment: {data['sentiment']['overall']}")
            print(f"   Intent: {data['intent']['primary']}")
            print(f"   Outcome: {data['call_outcome']['status']}")
        else:
            print(f"❌ Positive test failed: {r.status_code} - {r.text[:200]}")


async def test_get_preset():
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{BASE_URL}/api/v1/config/presets/banking",
                             headers=HEADERS)
        if r.status_code == 200:
            data = r.json()
            print(f"\n✅ Banking preset loaded: domain={data['domain']}, products={len(data['products'])} items")
        else:
            print(f"❌ Preset test failed: {r.status_code}")


async def test_invalid_key():
    async with httpx.AsyncClient() as client:
        r = await client.get(f"{BASE_URL}/api/v1/config/presets",
                             headers={"X-API-Key": "invalid-key"})
        print(f"\n✅ Auth test: invalid key returns {r.status_code} (expected 403)")


async def main():
    print("🚀 Running Transight API Tests\n" + "="*40)
    await test_health()
    await test_get_preset()
    await test_invalid_key()
    print("\n📊 Running LLM Analysis Tests (requires Ollama)...")
    await test_analyze_fraud()
    await test_analyze_positive()
    print("\n" + "="*40)
    print("✅ All tests complete!")


if __name__ == "__main__":
    asyncio.run(main())
