# FastAPI Migration Guide

## 🚀 Updated to FastAPI!

The project has been migrated from Streamlit to **FastAPI** for a more flexible, production-ready REST API architecture.

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Configure Environment
```bash
cp .env.example .env
# Edit .env and add your API key
```

### 3. Run the API

**Development (with auto-reload):**
```bash
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

**Production:**
```bash
uvicorn api:app --host 0.0.0.0 --port 8000 --workers 4
```

**Docker:**
```bash
docker-compose up -d
```

### 4. Access the API

- **Interactive API Docs (Swagger):** http://localhost:8000/docs
- **Alternative Docs (ReDoc):** http://localhost:8000/redoc
- **Health Check:** http://localhost:8000/health

## 📚 API Endpoints

### General
- `GET /` - API welcome message
- `GET /health` - Health check endpoint
- `GET /config` - Get current configuration

### Crawling
- `POST /crawl/search` - Start search-based crawl
- `POST /crawl/csv` - Start CSV-based crawl (file upload)

### Jobs
- `GET /jobs` - List all jobs
- `GET /jobs/{job_id}` - Get job status and results
- `DELETE /jobs/{job_id}` - Delete a job

### Results
- `GET /jobs/{job_id}/results/summary` - Get summarized results
- `GET /jobs/{job_id}/download/csv` - Download CSV report
- `GET /jobs/{job_id}/download/excel` - Download Excel report
- `GET /jobs/{job_id}/download/reports` - List all available reports

## 💡 Usage Examples

### Example 1: Search-Based Crawl

**Request:**
```bash
curl -X POST "http://localhost:8000/crawl/search" \
  -H "Content-Type: application/json" \
  -d '{
    "search_term": "Software development consultancy Finland",
    "num_results": 5,
    "goal": "Company values and culture"
  }'
```

**Response:**
```json
{
  "job_id": "job_abc123_20260215_120000",
  "status": "pending",
  "message": "Search crawl job created. Check status at /jobs/job_abc123_20260215_120000"
}
```

### Example 2: Check Job Status

**Request:**
```bash
curl "http://localhost:8000/jobs/job_abc123_20260215_120000"
```

**Response (while processing):**
```json
{
  "job_id": "job_abc123_20260215_120000",
  "status": "processing",
  "progress": {
    "stage": "crawling",
    "current": 2,
    "total": 5
  },
  "results": null,
  "error": null
}
```

**Response (completed):**
```json
{
  "job_id": "job_abc123_20260215_120000",
  "status": "completed",
  "progress": {
    "stage": "completed",
    "current": 5,
    "total": 5
  },
  "results": {
    "success": true,
    "search_term": "Software development consultancy Finland",
    "num_companies": 5,
    "reports": {
      "aggregate_csv": "reports/aggregate_results_20260215_120000.csv",
      "aggregate_excel": "reports/aggregate_results_20260215_120000.xlsx"
    }
  },
  "error": null
}
```

### Example 3: CSV Upload

**Request:**
```bash
curl -X POST "http://localhost:8000/crawl/csv" \
  -F "file=@sample_companies.csv"
```

**Response:**
```json
{
  "job_id": "job_def456_20260215_120500",
  "status": "pending",
  "message": "CSV crawl job created for 10 URLs. Check status at /jobs/job_def456_20260215_120500"
}
```

### Example 4: Get Summary Results

**Request:**
```bash
curl "http://localhost:8000/jobs/job_abc123_20260215_120000/results/summary"
```

**Response:**
```json
{
  "job_id": "job_abc123_20260215_120000",
  "num_companies": 5,
  "companies": [
    {
      "company_name": "Futurice",
      "website": "https://futurice.com",
      "soft_values": ["caring", "trust", "transparency", "learning"],
      "hard_values": ["innovation", "quality", "agility"],
      "summary": "Futurice emphasizes people-centric values...",
      "confidence_score": 0.92
    }
  ]
}
```

### Example 5: Download Reports

**CSV Report:**
```bash
curl -O "http://localhost:8000/jobs/job_abc123_20260215_120000/download/csv"
```

**Excel Report:**
```bash
curl -O "http://localhost:8000/jobs/job_abc123_20260215_120000/download/excel"
```

## 🐍 Python Client Example

```python
import requests
import time

# Start a crawl
response = requests.post(
    "http://localhost:8000/crawl/search",
    json={
        "search_term": "Software development consultancy Finland",
        "num_results": 5,
        "goal": "Company values and culture"
    }
)
job_id = response.json()["job_id"]
print(f"Job started: {job_id}")

# Poll for completion
while True:
    status_response = requests.get(f"http://localhost:8000/jobs/{job_id}")
    status = status_response.json()
    
    print(f"Status: {status['status']}")
    
    if status["status"] == "completed":
        # Get results
        results = requests.get(f"http://localhost:8000/jobs/{job_id}/results/summary")
        print(results.json())
        break
    elif status["status"] == "failed":
        print(f"Error: {status['error']}")
        break
    
    time.sleep(5)  # Wait 5 seconds before checking again
```

## 🔑 Key Differences from Streamlit Version

### Advantages of FastAPI:
1. ✅ **RESTful API** - Can be integrated into any frontend or backend system
2. ✅ **Background Jobs** - Non-blocking crawl operations
3. ✅ **Auto-generated Docs** - Interactive Swagger UI at `/docs`
4. ✅ **Scalable** - Can run multiple workers, add load balancing
5. ✅ **Production Ready** - Better for deployment, CI/CD, microservices
6. ✅ **Language Agnostic** - Can be called from any programming language
7. ✅ **Async Native** - Better performance for I/O operations

### Migration Notes:
- **Port Changed**: 8501 (Streamlit) → 8000 (FastAPI)
- **Access Method**: Web UI → REST API
- **Job Management**: Now asynchronous with job tracking
- **Results**: Returned via API endpoints instead of UI display

## 📊 Architecture

```
Client (curl, Python, JS, etc.)
    ↓
FastAPI Server (api.py)
    ↓
Background Jobs
    ↓
Orchestrator → Crawler → Analyzer → Reports
    ↓
Results stored in memory (job_results)
    ↓
Client polls /jobs/{job_id} for status
    ↓
Download reports via /download endpoints
```

## 🔧 Production Considerations

### For Production Deployment:

1. **Use a proper job queue** (replace in-memory storage):
   - Redis + Celery
   - RabbitMQ + Celery
   - AWS SQS
   - Azure Queue Storage

2. **Add authentication**:
   ```python
   from fastapi.security import HTTPBearer
   ```

3. **Rate limiting**:
   ```bash
   pip install slowapi
   ```

4. **Database for persistence**:
   - PostgreSQL
   - MongoDB
   - SQLite for smaller deployments

5. **Run with multiple workers**:
   ```bash
   uvicorn api:app --workers 4 --host 0.0.0.0 --port 8000
   ```

6. **Use a reverse proxy**:
   - Nginx
   - Traefik
   - AWS ALB

## 🆚 When to Use Which?

**Use FastAPI when:**
- Building a production service
- Need API integration with other systems
- Want to scale horizontally
- Building microservices architecture
- Need proper job queue management

**Use Streamlit when:**
- Quick prototypes and demos
- Internal tools for non-technical users
- Data science presentations
- Simple dashboards

## 📝 Notes

- The original `app.py` (Streamlit version) is still available if needed
- All core logic (`orchestrator.py`, `crawler.py`, `analyzer.py`, `report_generator.py`) remains unchanged
- Job results are stored in memory - restart will clear them (use Redis/DB for production)
- Maximum of 50 jobs stored by default (can be configured)

## 🐛 Troubleshooting

**Port already in use:**
```bash
# Change port
uvicorn api:app --port 8001
```

**Can't access from other machines:**
```bash
# Make sure to bind to 0.0.0.0
uvicorn api:app --host 0.0.0.0 --port 8000
```

**Docker container won't start:**
```bash
docker-compose logs -f
```

---

For the original Streamlit documentation, see [README.md](README.md).
