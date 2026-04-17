# Day 12 Lab - Cau Tra Loi Nhiem Vu

Sinh vien: Huynh Nhut Huy  
Ma so sinh vien: 2A202600084  
Ngay: 2026-04-17

## Phan 1: Localhost va Production

### Bai 1.1: Cac anti-pattern tim duoc
1. Secret va config de bi hardcode trong code local.
2. Port co dinh lam app kho deploy len cloud vi platform se inject `PORT`.
3. Che do debug phu hop de phat trien nhung khong phu hop production.
4. Khong co `/health` va `/ready` thi platform khong biet app co khoe hay khong.
5. Khong co xac thuc o endpoint agent se de lo API cong khai.
6. Khong co rate limiting de bi spam hoac qua tai.
7. Khong co cost guard thi chi phi co the tang khong kiem soat.
8. Chi dung state trong RAM se kho scale va kho phuc hoi sau restart.

### Bai 1.3: Bang so sanh
| Tinh nang | Ban develop | Ban production | Tai sao quan trong |
|---------|---------|------------|----------------|
| Cau hinh | Hardcode hoac chi dung local | Doc tu environment variables | De deploy linh hoat va an toan hon |
| Port | Co dinh | Doc tu `PORT` | Bat buoc voi Railway/Render |
| Logging | `print()` hoac log don gian | Log JSON co cau truc | De doc log va debug tren cloud |
| Health checks | Thuong khong co | Co `/health` va `/ready` | Platform co the healthcheck va restart |
| Authentication | Thuong khong co | Can `X-API-Key` cho `/ask` | Bao ve endpoint agent |
| Rate limiting | Thuong khong co | Sliding window theo user | Giam abuse va qua tai |
| Cost guard | Thuong khong co | Gioi han ngan sach uoc tinh | Kiem soat chi phi |
| Shutdown | Dot ngot | Lifespan shutdown | Giam request loi khi redeploy |

## Phan 2: Docker

### Bai 2.1: Tra loi ve Dockerfile
1. Base image: `python:3.11-slim`
2. Working directory: stage builder dung `/install`, stage runtime dung `/app`
3. `COPY requirements.txt` truoc de tan dung Docker cache khi chua doi dependencies.
4. `CMD` la lenh mac dinh cua container, con `ENTRYPOINT` bien container thanh mot executable co dinh.

### Bai 2.3: So sanh kich thuoc image
- Production image do duoc local: khoang `263 MB`
- Multi-stage build cai dependency o builder roi moi copy sang runtime
- Ly do image production gon hon: khong giu lai build artifact va tooling khong can thiet

## Phan 3: Cloud Deployment

### Bai 3.1: Deploy len Railway
- URL: https://day12-agent-production-dfa5.up.railway.app
- Nen tang: Railway
- Da verify duoc cac endpoint `/`, `/get`, `/health`, `/ready`, `/ask`
- Anh man hinh se bo sung trong thu muc `screenshots/`

## Phan 4: API Security

### Bai 4.1-4.3: Ket qua test
- `GET /health` tra `{"status":"ok","version":"1.0.0"}`
- `GET /ready` tra `{"status":"ready"}`
- `POST /ask` khong co `X-API-Key` tra `401`
- `POST /ask` co API key hop le tra `200`
- `GET /` va `GET /get` hien JSON thong bao service dang hoat dong va mode hien tai (`real_llm` hoac `mock_llm`)
- Rate limit mac dinh duoc dat la `10 request/phut/user`
- Neu co `OPENAI_API_KEY`, app se dung real OpenAI LLM; neu khong co, app fallback sang MockLLM

### Bai 4.4: Cach lam cost guard
Ung dung uoc tinh token dua tren do dai cau hoi, quy doi sang chi phi USD bang he so co dinh, luu tong chi phi theo tung user trong memory, va tra `429` khi vuot ngan sach cau hinh.

## Phan 5: Scaling va Reliability

### Bai 5.1-5.5: Ghi chu trien khai
- Docker image dung multi-stage build
- Runtime container chay bang non-root user
- FastAPI co `/health` va `/ready` de orchestration kiem tra
- Logging duoc format thanh JSON co cau truc
- CORS duoc bat de giao dien static co the goi API
- Rate limit va cost guard dang chay trong memory
- Redis da duoc chuan bi trong `docker-compose.yml` va `REDIS_URL`, san sang cho buoc mo rong sau
- `DEPLOYMENT.md` chua public URL va lenh test
