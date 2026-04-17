# Thong Tin Deploy

## Public URL
https://day12-agent-production-dfa5.up.railway.app

## Nen tang
Railway

## Lenh test

### Kiem tra root
```bash
curl https://day12-agent-production-dfa5.up.railway.app/
curl https://day12-agent-production-dfa5.up.railway.app/get
```

### Health check
```bash
curl https://day12-agent-production-dfa5.up.railway.app/health
```

### Ready check
```bash
curl https://day12-agent-production-dfa5.up.railway.app/ready
```

### Test API co xac thuc
```bash
curl -X POST https://day12-agent-production-dfa5.up.railway.app/ask \
  -H "X-API-Key: YOUR_KEY" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"test","question":"Lai suat tiet kiem?"}'
```

## Bien moi truong da dung
- PORT
- OPENAI_API_KEY
- AGENT_API_KEY
- RATE_LIMIT_RPM
- COST_BUDGET_USD
- LLM_MODEL
- JUDGE_MODEL
- LOG_LEVEL
- APP_VERSION
- REDIS_URL

## Screenshots
- [Service running](screenshots/running.png)
- [Test results](screenshots/test.png)
