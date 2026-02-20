# Sample Conversations for Testing Transight API

## Sample 1: Fraud/Unauthorized Transaction (HIGH RISK)

```
Agent: Thank you for calling Horizon Bank customer support. This call may be recorded for quality purposes. How can I help you today?

Customer: Haan, mujhe bahut pareshani ho rahi hai. Mera account se kisi ne 15,000 rupees nikal liye bina meri permission ke! (Yes, I'm very troubled. Someone withdrew 15,000 rupees from my account without my permission!)

Agent: I understand this must be very stressful for you. Can you please tell me your account number or registered mobile number so I can pull up your account?

Customer: My mobile is 9876543210. But this is really bad — I want my money back NOW. If you can't help me I'll go to the cyber crime department!

Agent: I completely understand your concern and I'm sorry this happened. I've pulled up your account. I can see an unauthorized debit of 15,000 rupees made yesterday at 11:45 PM. Let me immediately flag this as suspicious activity and block any further transactions.

Customer: Yes please do that! Is my money safe now?

Agent: I've blocked your card as a precautionary measure. I'm now initiating a dispute investigation. You should receive a provisional credit within 7 to 10 business days while we investigate. We will also send you a reference number by SMS.

Customer: Okay. Thank you. Please resolve this fast.

Agent: Absolutely. Your dispute reference number is DIS2024089. Is there anything else I can help you with?

Customer: No, that's all. Please hurry.

Agent: We will. Have a good day. Thank you for banking with Horizon Bank.
```

---

## Sample 2: Loan Inquiry (LOW RISK - POSITIVE)

```
Agent: Good morning! Thank you for calling Horizon Bank. This call is recorded for quality. My name is Priya, how can I assist you today?

Customer: Hi Priya, I'm interested in taking a home loan. What are the current interest rates?

Agent: Great choice! We currently offer home loans starting from 8.5% per annum for salaried individuals and 9% for self-employed. The loan tenure can go up to 30 years. What is the approximate loan amount you're looking for?

Customer: Around 50 lakhs. I'm salaried.

Agent: Wonderful! For 50 lakhs over 20 years at 8.5%, your approximate EMI would be around 43,391 rupees per month. We also have a special festive offer with zero processing fees until end of this month. Would you like me to schedule an appointment with our home loan specialist?

Customer: Yes please, that would be great!

Agent: Perfect, I'll book you for tomorrow at 11 AM at your nearest branch. You'll need to bring your last 3 salary slips, form 16, bank statements for 6 months, and your Aadhaar and PAN card.

Customer: Thank you so much Priya, that was very helpful!

Agent: My pleasure! Is there anything else I can help you with today?

Customer: No, that's all. Thank you!

Agent: Thank you for calling Horizon Bank. Have a wonderful day!
```

---

## Sample 3: Billing Dispute - Telecom (MEDIUM RISK)

```
Agent: Thank you for calling ZenTel customer support. How can I help you today?

Customer: I'm very upset! My bill this month is 2,500 rupees but I'm on a 999 rupee plan. This is completely wrong. You people are cheating customers!

Agent: I apologize for the confusion, sir. May I have your mobile number to check your account?

Customer: 8765432109.

Agent: Thank you. I can see your account. I notice you used 15GB of data beyond your plan limit, which incurred additional charges of 1,500 rupees at 100 rupees per GB. Your plan includes only 5GB data.

Customer: That's ridiculous! No one told me that! I want a full waiver or I'm going to file a TRAI complaint!

Agent: I understand your frustration. As a goodwill gesture, I can offer you a 50% waiver on the excess data charges — that's 750 rupees credit. Additionally, I'd like to upgrade you to our 1,299 rupee plan which includes 30GB data to avoid this situation in future.

Customer: Fine, I'll accept the 750 credit. And activate the new plan from next month.

Agent: Done, sir. 750 rupees credit has been applied. The new plan will activate from your next billing cycle. Is there anything else?

Customer: No, but this better not happen again.

Agent: Absolutely. Thank you for your patience. Have a good day.
```

---

## API Request Examples

### Text Analysis Request
```bash
curl -X POST http://localhost:8000/api/v1/analyze/text \
  -H "Content-Type: application/json" \
  -H "X-API-Key: transight-demo-key-2024" \
  -d '{
    "transcript": "Agent: Thank you for calling...\nCustomer: I need help with...",
    "conversation_id": "TEST-001",
    "client_config": {
      "client_id": "horizon_bank",
      "domain": "banking",
      "products": ["savings_account", "credit_card", "home_loan"],
      "risk_keywords": ["fraud", "unauthorized", "stolen", "cybercrime"]
    }
  }'
```

### Audio Analysis Request
```bash
curl -X POST http://localhost:8000/api/v1/analyze/audio \
  -H "X-API-Key: transight-demo-key-2024" \
  -F "audio_file=@call_recording.wav" \
  -F "conversation_id=AUDIO-001"
```

### Get Domain Preset
```bash
curl http://localhost:8000/api/v1/config/presets/banking \
  -H "X-API-Key: transight-demo-key-2024"
```
