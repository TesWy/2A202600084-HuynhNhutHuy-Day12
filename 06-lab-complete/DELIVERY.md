# Bao Cao Nop Bai Lab 12

Sinh vien: Huynh Nhut Huy  
Ma hoc vien: 2A202600084  
Ngay: 2026-04-17  

## Checklist
- [x] Docker image build thanh cong
- [x] Kiem thu local dat cho cac endpoint chinh
- [x] Deploy production len Railway
- [x] Public URL truy cap duoc
- [x] `/health` tra ve HTTP 200
- [x] `/ask` tra loi duoc khi co API key hop le
- [x] `/ask` tra ve 401 khi thieu API key
- [x] Giao dien chat deploy len GitHub Pages
- [x] Tai lieu README da cap nhat

## Deliverables
- Production API: https://day12-agent-production-dfa5.up.railway.app
- GitHub Pages UI: https://teswy.github.io/2A202600084-HuynhNhutHuy-Day12/ui/
- GitHub Repo: https://github.com/teswy/2A202600084-HuynhNhutHuy-Day12

## Bang chung
- Thu muc `screenshots/` duoc tao san de bo sung anh man hinh truoc khi nop

## Van de gap phai va cach xu ly
1. Railway CLI bi mat lien ket service sau moi session  
   Cach xu ly: chay lai `railway link` va uu tien kiem tra/cap nhat bien moi truong trong Dashboard.
2. PowerShell hien thi tieng Viet bi loi encoding  
   Cach xu ly: day la loi hien thi, khong anh huong API response; kiem tra bang JSON response thuc te.
3. Root domain Railway tra `{"detail":"Not Found"}`  
   Cach xu ly: bo sung `GET /` va `GET /get` de trinh duyet mo truc tiep domain se thay trang thai service.
4. Runtime can vua ho tro demo offline, vua ho tro real LLM  
   Cach xu ly: uu tien dung OpenAI khi co API key, va chi fallback sang MockLLM khi khong co key.

## Bai hoc rut ra
- Nen dua tat ca cau hinh vao env de de deploy va de doi moi truong
- Healthcheck va readiness probe la bat buoc neu muon deploy on dinh
- Route than thien o root domain giup demo tren browser ro rang hon
- Fallback ro rang giup app van chay duoc khi thieu API key, nhung van giu duong nang cap len real LLM
- Can test ca local Docker va public URL truoc khi nop bai
