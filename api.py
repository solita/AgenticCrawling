"""
FastAPI Application for AI-Assisted Web Crawling Platform
Provides RESTful API endpoints for search and CSV-based crawling
"""
from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, HttpUrl
from typing import List, Optional, Dict, Any
import asyncio
from pathlib import Path
import pandas as pd
from loguru import logger
import sys
from datetime import datetime
import json
import uuid

from orchestrator import CrawlOrchestrator
from config import settings

# Configure logger
logger.remove()
logger.add(sys.stderr, level="INFO")

# Initialize FastAPI app
app = FastAPI(
    title="AI Web Crawler API",
    description="AI-powered web crawling platform for company values analysis",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for job results (use Redis/DB for production)
job_results: Dict[str, Dict[str, Any]] = {}

# Request/Response Models
class SearchCrawlRequest(BaseModel):
    search_term: str = Field(..., description="Search query term", min_length=1)
    num_results: int = Field(5, description="Number of search results to crawl", ge=1, le=20)
    goal: str = Field("Company values and culture", description="Crawl goal to guide AI navigation")

class CrawlResponse(BaseModel):
    job_id: str
    status: str
    message: str

class JobStatusResponse(BaseModel):
    job_id: str
    status: str  # pending, processing, completed, failed
    progress: Optional[Dict[str, Any]] = None
    results: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

class CompanyValuesSummary(BaseModel):
    company_name: str
    website: str
    soft_values: List[str]
    hard_values: List[str]
    summary: str
    confidence_score: float


# Helper functions
def create_job_id() -> str:
    """Generate unique job ID"""
    return f"job_{uuid.uuid4().hex[:12]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

def sanitize_results(results: Dict[str, Any]) -> Dict[str, Any]:
    """Remove non-serializable objects from results"""
    if not results:
        return results
    
    import pandas as pd
    
    sanitized = {}
    for key, value in results.items():
        # Skip DataFrames and non-serializable types
        if isinstance(value, (pd.DataFrame, type)):
            continue
            
        if key == "analyses" and isinstance(value, list):
            # Convert analysis objects to dicts
            sanitized_analyses = []
            for a in value:
                if hasattr(a, '__dict__'):
                    sanitized_analyses.append({
                        "company_name": getattr(a, 'company_name', ''),
                        "website": getattr(a, 'website', ''),
                        "soft_values": getattr(a, 'soft_values', []),
                        "hard_values": getattr(a, 'hard_values', []),
                        "summary": getattr(a, 'summary', ''),
                        "confidence_score": getattr(a, 'confidence_score', 0.0)
                    })
                else:
                    sanitized_analyses.append(a)
            sanitized[key] = sanitized_analyses
        elif key == "reports" and isinstance(value, dict):
            # Keep only string paths, skip DataFrames
            sanitized[key] = {
                k: v for k, v in value.items() 
                if isinstance(v, str) and not isinstance(v, (pd.DataFrame, type))
            }
        elif isinstance(value, (str, int, float, bool, list, dict, type(None))):
            # Only include basic serializable types
            sanitized[key] = value
    
    return sanitized

async def process_search_crawl(job_id: str, search_term: str, num_results: int, goal: str):
    """Background task to process search-based crawl"""
    try:
        job_results[job_id]["status"] = "processing"
        job_results[job_id]["progress"] = {"stage": "initializing", "current": 0, "total": num_results}
        
        logger.info(f"Job {job_id}: Starting search crawl for '{search_term}'")
        
        orchestrator = CrawlOrchestrator()
        
        # Update progress
        job_results[job_id]["progress"] = {"stage": "crawling", "current": 0, "total": num_results}
        
        # Run the crawl
        results = await orchestrator.run_search_based_crawl(search_term, num_results, goal)
        
        if results.get("success"):
            job_results[job_id]["status"] = "completed"
            job_results[job_id]["results"] = results
            job_results[job_id]["progress"] = {"stage": "completed", "current": num_results, "total": num_results}
            logger.info(f"Job {job_id}: Completed successfully")
        else:
            job_results[job_id]["status"] = "failed"
            job_results[job_id]["error"] = results.get("error", "Unknown error")
            logger.error(f"Job {job_id}: Failed - {job_results[job_id]['error']}")
            
    except Exception as e:
        logger.error(f"Job {job_id}: Exception - {str(e)}")
        job_results[job_id]["status"] = "failed"
        job_results[job_id]["error"] = str(e)

async def process_csv_crawl(job_id: str, csv_path: Path):
    """Background task to process CSV-based crawl"""
    try:
        job_results[job_id]["status"] = "processing"
        job_results[job_id]["progress"] = {"stage": "initializing", "current": 0, "total": 0}
        
        logger.info(f"Job {job_id}: Starting CSV crawl from {csv_path}")
        
        orchestrator = CrawlOrchestrator()
        
        # Update progress
        job_results[job_id]["progress"] = {"stage": "crawling", "current": 0, "total": 0}
        
        # Run the crawl
        results = await orchestrator.run_csv_based_crawl(csv_path)
        
        if results.get("success"):
            job_results[job_id]["status"] = "completed"
            job_results[job_id]["results"] = results
            num_companies = results.get("num_companies", 0)
            job_results[job_id]["progress"] = {"stage": "completed", "current": num_companies, "total": num_companies}
            logger.info(f"Job {job_id}: Completed successfully")
        else:
            job_results[job_id]["status"] = "failed"
            job_results[job_id]["error"] = results.get("error", "Unknown error")
            logger.error(f"Job {job_id}: Failed - {job_results[job_id]['error']}")
            
    except Exception as e:
        logger.error(f"Job {job_id}: Exception - {str(e)}")
        job_results[job_id]["status"] = "failed"
        job_results[job_id]["error"] = str(e)


# API Endpoints
@app.get("/", tags=["General"])
async def root():
    """API root endpoint with welcome message"""
    return {
        "message": "AI Web Crawler API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health", tags=["General"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "llm_model": settings.llm_model,
        "api_configured": bool(settings.openai_api_key or settings.anthropic_api_key)
    }

@app.post("/crawl/search", response_model=CrawlResponse, tags=["Crawling"])
async def crawl_search(request: SearchCrawlRequest, background_tasks: BackgroundTasks):
    """
    Start a search-based crawl job
    
    The job runs in the background. Use the returned job_id to check status and retrieve results.
    """
    job_id = create_job_id()
    
    # Initialize job
    job_results[job_id] = {
        "status": "pending",
        "created_at": datetime.now().isoformat(),
        "request": request.dict(),
        "progress": None,
        "results": None,
        "error": None
    }
    
    # Add to background tasks
    background_tasks.add_task(
        process_search_crawl,
        job_id,
        request.search_term,
        request.num_results,
        request.goal
    )
    
    logger.info(f"Created job {job_id} for search: '{request.search_term}'")
    
    return CrawlResponse(
        job_id=job_id,
        status="pending",
        message=f"Search crawl job created. Check status at /jobs/{job_id}"
    )

@app.post("/crawl/csv", response_model=CrawlResponse, tags=["Crawling"])
async def crawl_csv(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    """
    Start a CSV-based crawl job
    
    Upload a CSV file with 'url' column (and optionally 'company' column).
    The job runs in the background. Use the returned job_id to check status and retrieve results.
    """
    # Validate file
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="File must be a CSV")
    
    job_id = create_job_id()
    
    # Save uploaded file
    upload_dir = Path("outputs/uploads")
    upload_dir.mkdir(parents=True, exist_ok=True)
    csv_path = upload_dir / f"{job_id}_{file.filename}"
    
    try:
        content = await file.read()
        with open(csv_path, "wb") as f:
            f.write(content)
        
        # Validate CSV has required columns
        df = pd.read_csv(csv_path)
        if 'url' not in df.columns:
            csv_path.unlink()  # Delete invalid file
            raise HTTPException(status_code=400, detail="CSV must contain 'url' column")
        
    except pd.errors.EmptyDataError:
        raise HTTPException(status_code=400, detail="CSV file is empty")
    except Exception as e:
        if csv_path.exists():
            csv_path.unlink()
        raise HTTPException(status_code=400, detail=f"Invalid CSV file: {str(e)}")
    
    # Initialize job
    job_results[job_id] = {
        "status": "pending",
        "created_at": datetime.now().isoformat(),
        "request": {"filename": file.filename, "num_urls": len(df)},
        "progress": None,
        "results": None,
        "error": None
    }
    
    # Add to background tasks
    background_tasks.add_task(process_csv_crawl, job_id, csv_path)
    
    logger.info(f"Created job {job_id} for CSV: '{file.filename}' with {len(df)} URLs")
    
    return CrawlResponse(
        job_id=job_id,
        status="pending",
        message=f"CSV crawl job created for {len(df)} URLs. Check status at /jobs/{job_id}"
    )

@app.get("/jobs/{job_id}", response_model=JobStatusResponse, tags=["Jobs"])
async def get_job_status(job_id: str):
    """
    Get status and results of a crawl job
    
    Returns current status, progress, and results (when completed).
    """
    if job_id not in job_results:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    job = job_results[job_id]
    
    return JobStatusResponse(
        job_id=job_id,
        status=job["status"],
        progress=job.get("progress"),
        results=sanitize_results(job.get("results")) if job.get("results") else None,
        error=job.get("error")
    )

@app.get("/jobs", tags=["Jobs"])
async def list_jobs(limit: int = 50):
    """
    List all jobs (most recent first)
    
    Returns summary of all crawl jobs.
    """
    jobs = []
    for job_id, job_data in sorted(job_results.items(), key=lambda x: x[1]["created_at"], reverse=True)[:limit]:
        jobs.append({
            "job_id": job_id,
            "status": job_data["status"],
            "created_at": job_data["created_at"],
            "request_type": "search" if "search_term" in job_data["request"] else "csv",
            "num_companies": job_data["results"].get("num_companies") if job_data.get("results") else None
        })
    
    return {"jobs": jobs, "total": len(job_results)}

@app.get("/jobs/{job_id}/results/summary", tags=["Results"])
async def get_job_summary(job_id: str):
    """
    Get summarized results for a completed job
    
    Returns only the key insights without full crawl data.
    """
    if job_id not in job_results:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    job = job_results[job_id]
    
    if job["status"] != "completed":
        raise HTTPException(status_code=400, detail=f"Job is {job['status']}, not completed")
    
    results = job["results"]
    analyses = results.get("analyses", [])
    
    summary = []
    for analysis in analyses:
        summary.append(CompanyValuesSummary(
            company_name=analysis.company_name,
            website=analysis.website,
            soft_values=analysis.soft_values,
            hard_values=analysis.hard_values,
            summary=analysis.summary,
            confidence_score=analysis.confidence_score
        ))
    
    return {
        "job_id": job_id,
        "num_companies": len(summary),
        "companies": summary
    }

@app.get("/jobs/{job_id}/download/csv", tags=["Downloads"])
async def download_csv(job_id: str):
    """
    Download aggregate results as CSV
    """
    if job_id not in job_results:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    job = job_results[job_id]
    
    if job["status"] != "completed":
        raise HTTPException(status_code=400, detail=f"Job is {job['status']}, not completed")
    
    results = job["results"]
    reports = results.get("reports", {})
    
    csv_path = reports.get("aggregate_csv")
    if not csv_path or not Path(csv_path).exists():
        raise HTTPException(status_code=404, detail="CSV file not found")
    
    return FileResponse(
        path=csv_path,
        media_type="text/csv",
        filename=Path(csv_path).name
    )

@app.get("/jobs/{job_id}/download/excel", tags=["Downloads"])
async def download_excel(job_id: str):
    """
    Download aggregate results as Excel
    """
    if job_id not in job_results:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    job = job_results[job_id]
    
    if job["status"] != "completed":
        raise HTTPException(status_code=400, detail=f"Job is {job['status']}, not completed")
    
    results = job["results"]
    reports = results.get("reports", {})
    
    excel_path = reports.get("aggregate_excel")
    if not excel_path or not Path(excel_path).exists():
        raise HTTPException(status_code=404, detail="Excel file not found")
    
    return FileResponse(
        path=excel_path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=Path(excel_path).name
    )

@app.get("/jobs/{job_id}/download/reports", tags=["Downloads"])
async def list_reports(job_id: str):
    """
    List all available report files for a job
    """
    if job_id not in job_results:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    job = job_results[job_id]
    
    if job["status"] != "completed":
        raise HTTPException(status_code=400, detail=f"Job is {job['status']}, not completed")
    
    results = job["results"]
    reports = results.get("reports", {})
    
    # Handle case where reports might not be a dict
    if not isinstance(reports, dict):
        reports = {}
    
    available_reports = {}
    for report_type, path in reports.items():
        if path and isinstance(path, str) and Path(path).exists():
            available_reports[report_type] = {
                "path": str(path),
                "filename": Path(path).name,
                "size": Path(path).stat().st_size
            }
    
    return {
        "job_id": job_id,
        "reports": available_reports
    }

@app.delete("/jobs/{job_id}", tags=["Jobs"])
async def delete_job(job_id: str):
    """
    Delete a job and its results
    """
    if job_id not in job_results:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    del job_results[job_id]
    
    return {"message": f"Job {job_id} deleted successfully"}

@app.get("/config", tags=["Configuration"])
async def get_config():
    """
    Get current API configuration (non-sensitive data)
    """
    return {
        "llm_model": settings.llm_model,
        "max_crawl_depth": settings.max_crawl_depth,
        "crawl_timeout": settings.crawl_timeout,
        "api_key_configured": bool(settings.openai_api_key or settings.anthropic_api_key),
        "user_agent": settings.user_agent
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
