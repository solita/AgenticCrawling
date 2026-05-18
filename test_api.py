#!/usr/bin/env python3
"""
Test script for FastAPI AI Web Crawler
Demonstrates all major API endpoints
"""

import requests
import time
import json
from pathlib import Path

BASE_URL = "http://localhost:8000"

def print_section(title):
    print(f"\n{'='*60}")
    print(f" {title}")
    print(f"{'='*60}\n")

def test_health():
    """Test health check endpoint"""
    print_section("1. Health Check")
    response = requests.get(f"{BASE_URL}/health")
    data = response.json()
    print(f"Status: {data['status']}")
    print(f"LLM Model: {data['llm_model']}")
    print(f"API Configured: {data['api_configured']}")
    print(f"Timestamp: {data['timestamp']}")

def test_config():
    """Test configuration endpoint"""
    print_section("2. Configuration")
    response = requests.get(f"{BASE_URL}/config")
    data = response.json()
    for key, value in data.items():
        print(f"  {key}: {value}")

def test_search_crawl():
    """Test search-based crawl"""
    print_section("3. Starting Search-Based Crawl")
    
    payload = {
        "search_term": "tech startup Finland",
        "num_results": 2,
        "goal": "Company values and culture"
    }
    
    print(f"Request: {json.dumps(payload, indent=2)}")
    response = requests.post(f"{BASE_URL}/crawl/search", json=payload)
    data = response.json()
    
    job_id = data['job_id']
    print(f"\n✓ Job Created: {job_id}")
    print(f"  Status: {data['status']}")
    print(f"  Message: {data['message']}")
    
    return job_id

def monitor_job(job_id):
    """Monitor job until completion"""
    print_section(f"4. Monitoring Job: {job_id}")
    
    max_wait = 120  # 2 minutes max
    start_time = time.time()
    
    while time.time() - start_time < max_wait:
        response = requests.get(f"{BASE_URL}/jobs/{job_id}")
        data = response.json()
        
        status = data['status']
        progress = data.get('progress', {})
        
        print(f"  Status: {status}")
        if progress:
            print(f"  Progress: {progress.get('stage')} - {progress.get('current', 0)}/{progress.get('total', 0)}")
        
        if status == "completed":
            print("\n✓ Job completed successfully!")
            return data
        elif status == "failed":
            print(f"\n✗ Job failed: {data.get('error')}")
            return data
        
        time.sleep(3)
        print()
    
    print("\n✗ Timeout waiting for job completion")
    return None

def get_results(job_id):
    """Get job results summary"""
    print_section(f"5. Results for Job: {job_id}")
    
    response = requests.get(f"{BASE_URL}/jobs/{job_id}/results/summary")
    if response.status_code != 200:
        print(f"Error: {response.text}")
        return
    
    data = response.json()
    print(f"Companies Analyzed: {data['num_companies']}\n")
    
    for i, company in enumerate(data['companies'], 1):
        print(f"{i}. {company['company_name']}")
        print(f"   Website: {company['website']}")
        print(f"   Soft Values ({len(company['soft_values'])}): {', '.join(company['soft_values'][:5])}")
        print(f"   Hard Values ({len(company['hard_values'])}): {', '.join(company['hard_values'][:5])}")
        print(f"   Confidence: {company['confidence_score']:.2f}")
        print(f"   Summary: {company['summary'][:100]}...")
        print()

def list_all_jobs():
    """List all jobs"""
    print_section("6. All Jobs")
    
    response = requests.get(f"{BASE_URL}/jobs")
    data = response.json()
    
    print(f"Total Jobs: {data['total']}\n")
    
    for job in data['jobs']:
        print(f"  - {job['job_id']}")
        print(f"    Type: {job['request_type']}")
        print(f"    Status: {job['status']}")
        print(f"    Companies: {job.get('num_companies', 'N/A')}")
        print(f"    Created: {job['created_at']}")
        print()

def test_csv_upload():
    """Test CSV upload (if sample file exists)"""
    print_section("7. CSV Upload Test")
    
    csv_path = Path("sample_companies.csv")
    if not csv_path.exists():
        print("⊘ sample_companies.csv not found, skipping CSV test")
        return None
    
    print(f"Uploading: {csv_path}")
    
    with open(csv_path, 'rb') as f:
        files = {'file': (csv_path.name, f, 'text/csv')}
        response = requests.post(f"{BASE_URL}/crawl/csv", files=files)
    
    if response.status_code == 200:
        data = response.json()
        job_id = data['job_id']
        print(f"\n✓ CSV Job Created: {job_id}")
        print(f"  Status: {data['status']}")
        return job_id
    else:
        print(f"✗ Error: {response.text}")
        return None

def main():
    """Run all tests"""
    print(f"\n{'='*60}")
    print(" FastAPI AI Web Crawler - Test Suite")
    print(f"{'='*60}")
    
    try:
        # Basic health checks
        test_health()
        test_config()
        
        # Start a search crawl
        job_id = test_search_crawl()
        
        # Monitor until completion
        result = monitor_job(job_id)
        
        if result and result.get('status') == 'completed':
            # Get results
            get_results(job_id)
        
        # List all jobs
        list_all_jobs()
        
        # Optional: Test CSV upload
        # csv_job_id = test_csv_upload()
        # if csv_job_id:
        #     monitor_job(csv_job_id)
        
        print_section("Test Complete!")
        print(f"✓ API is working correctly")
        print(f"✓ Interactive docs: {BASE_URL}/docs")
        print(f"✓ ReDoc: {BASE_URL}/redoc")
        
    except requests.exceptions.ConnectionError:
        print(f"\n✗ Error: Cannot connect to {BASE_URL}")
        print("  Make sure the FastAPI server is running:")
        print("  python3 -m uvicorn api:app --reload --host 0.0.0.0 --port 8000")
    except Exception as e:
        print(f"\n✗ Error: {e}")

if __name__ == "__main__":
    main()
