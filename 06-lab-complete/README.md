# Day 12 Lab - Tu May Cuc Bo Len Moi Truong Production

## Muc tieu
Lab nay dong goi tro ly AI VinBank thanh mot dich vu FastAPI co the van hanh theo kieu production, container hoa bang Docker, deploy len Railway, va cung cap giao dien chat tinh tren GitHub Pages. Runtime uu tien dung real OpenAI LLM khi co API key, va se tu dong fallback sang MockLLM khi khong co key.

## Kien truc
```text
Nguoi dung
  -> Giao dien chat (GitHub Pages)
  -> API Railway (FastAPI + Docker)
  -> OpenAI LLM neu co API key / MockLLM neu khong co
  -> Phan hoi
```

## Demo dang hoat dong
- API Railway: https://day12-agent-production-dfa5.up.railway.app
- Giao dien chat: https://teswy.github.io/2A202600084-HuynhNhutHuy-Day12/ui/
- Khi mo truc tiep domain Railway:
  - `GET /` hien thong tin trang thai
  - `GET /get` hien thong tin trang thai
  - `GET /health` dung cho healthcheck
  - Truong `runtime` cho biet dang chay `real_llm` hay `mock_llm`

## Cac API endpoint
| Method | Endpoint | Xac thuc | Mo ta | Vi du response |
| --- | --- | --- | --- | --- |
| `GET` | `/` | Khong | Endpoint than thien khi mo bang trinh duyet | `{"status":"ok","message":"..."}` |
| `GET` | `/get` | Khong | Alias de xem trang thai nhanh | `{"status":"ok","message":"..."}` |
| `GET` | `/health` | Khong | Kiem tra song con cua service | `{"status":"ok","version":"1.0.0"}` |
| `GET` | `/ready` | Khong | Kiem tra service san sang nhan request | `{"status":"ready"}` |
| `POST` | `/ask` | Can `X-API-Key` | Gui cau hoi ngan hang vao agent | `{"answer":"...","user_id":"test-huy"}` |

## Bien moi truong
| Bien | Bat buoc | Gia tri mac dinh | Y nghia |
| --- | --- | --- | --- |
| `OPENAI_API_KEY` | Khong | `""` | Neu co key thi app dung real OpenAI LLM, neu de trong thi fallback sang MockLLM |
| `AGENT_API_KEY` | Co | `dev-secret-key` | API key cho header `X-API-Key` khi goi `/ask` |
| `LLM_MODEL` | Khong | `gpt-4o-mini` | Model real dung cho generation khi co API key |
| `JUDGE_MODEL` | Khong | `gpt-4o-mini` | Model real dung cho judge khi co API key |
| `RATE_LIMIT_RPM` | Khong | `10` | Gioi han so request moi phut tren moi user |
| `COST_BUDGET_USD` | Khong | `10.0` | Ngan sach chi phi uoc tinh tren moi user |
| `REDIS_URL` | Khong | `redis://redis:6379/0` | Bien du phong cho shared state trong giai doan mo rong |
| `LOG_LEVEL` | Khong | `INFO` | Muc do logging |
| `PORT` | Khong | `8080` | Cong runtime cho Docker va Railway |
| `APP_VERSION` | Khong | `1.0.0` | Phien ban tra ve trong `/health` |

## Chay local
```powershell
cd D:\VinUni\assignments\day12_ha-tang-cloud_va_deployment\06-lab-complete
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
docker compose up --build
```

Entrypoint production la `app.main_secure:app`. Sau khi chay local, API mac dinh se co tai `http://localhost:8080`.

## Deploy len Railway
Quy trinh deploy da dung trong lab:

1. Dat Root Directory cua service la `06-lab-complete`
2. Build bang `Dockerfile` trong repo
3. Cau hinh cac bien moi truong nhu `AGENT_API_KEY`, `RATE_LIMIT_RPM`, `COST_BUDGET_USD`, `LLM_MODEL`, `JUDGE_MODEL`, `OPENAI_API_KEY`
4. Redeploy dich vu
5. Kiem tra lai `GET /`, `GET /get`, `GET /health`, `GET /ready`, va `POST /ask`

## Nhung gi da xay dung trong Day 12
- Docker hoa ung dung FastAPI
- Cau hinh deploy len Railway
- Dua cau hinh vao environment variables
- Dua service len production
- Tao giao dien chat tinh
- Tao workflow GitHub Pages CI/CD
- Thiet ke runtime lai: co API key thi dung real LLM, khong co key thi fallback sang MockLLM

## Tom tat cac ngay truoc
- Day 11: Guardrails, HITL, input/output filtering, va red-team testing
- Day 12: Docker, cloud deployment, Railway, GitHub Pages, va van hanh production co kiem soat

## Lenh test
PowerShell:

```powershell
$base = "https://day12-agent-production-dfa5.up.railway.app"
$headers = @{ "X-API-Key" = "<AGENT_API_KEY>" }

Invoke-RestMethod -Uri "$base/" -Method Get
Invoke-RestMethod -Uri "$base/get" -Method Get
Invoke-RestMethod -Uri "$base/health" -Method Get
Invoke-RestMethod -Uri "$base/ready" -Method Get

$body = @{
  question = "Lai suat tiet kiem VinBank?"
  user_id  = "test-huy"
} | ConvertTo-Json

Invoke-RestMethod -Uri "$base/ask" -Method Post -Headers $headers -Body $body -ContentType "application/json"
```

curl:

```bash
curl https://day12-agent-production-dfa5.up.railway.app/
curl https://day12-agent-production-dfa5.up.railway.app/get
curl https://day12-agent-production-dfa5.up.railway.app/health
curl https://day12-agent-production-dfa5.up.railway.app/ready

curl -X POST "https://day12-agent-production-dfa5.up.railway.app/ask" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: <AGENT_API_KEY>" \
  --data-raw '{"question":"Lai suat tiet kiem VinBank?","user_id":"test-huy"}'
```

## Ghi chu
- `app/main.py` duoc giu nguyen lam file mau/file cham
- `app/main_secure.py` la entrypoint production dang duoc Docker va Railway su dung
- Runtime hien tai uu tien real OpenAI LLM, va chi fallback sang `utils/mock_llm.py` khi khong tim thay API key
- Giao dien GitHub Pages khong nhung secret vao source public
