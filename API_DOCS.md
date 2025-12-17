# API Documentation

## Core Modules

### CrawlOrchestrator

Main coordinator for the entire pipeline.

```python
from orchestrator import CrawlOrchestrator
import asyncio

orchestrator = CrawlOrchestrator()

# Search-based crawl
results = await orchestrator.run_search_based_crawl(
    search_term="Software companies",
    num_results=5
)

# CSV-based crawl
from pathlib import Path
results = await orchestrator.run_csv_based_crawl(
    csv_path=Path("companies.csv")
)
```

**Returns**:
```python
{
    "success": bool,
    "search_term": str,  # If search-based
    "num_companies": int,
    "analyses": List[CompanyAnalysis],
    "reports": {
        "aggregate_excel": Path,
        "aggregate_dataframe": pd.DataFrame,
        "individual_reports_dir": Path
    }
}
```

### AIWebCrawler

Intelligent web crawler with AI navigation.

```python
from crawler import AIWebCrawler, crawl_single_site
import asyncio

# Using context manager
async with AIWebCrawler() as crawler:
    data = await crawler.crawl_website(
        url="https://example.com",
        max_pages=10
    )

# Or use helper function
data = await crawl_single_site("https://example.com")
```

**Returns**:
```python
{
    "url": str,
    "pages_crawled": List[{
        "url": str,
        "title": str,
        "content": str,
        "full_content": str
    }],
    "main_content": str,
    "metadata": dict
}
```

### ValuesAnalyzer

AI agent for extracting and analyzing values.

```python
from analyzer import ValuesAnalyzer

analyzer = ValuesAnalyzer()
analysis = await analyzer.analyze_company(crawl_data)
```

**Returns**: `CompanyAnalysis` dataclass:
```python
@dataclass
class CompanyAnalysis:
    company_name: str
    website: str
    values_text: str
    soft_values: List[str]
    hard_values: List[str]
    summary: str
    confidence_score: float
```

### InputCoordinator

Handles search and CSV input.

```python
from input_handler import InputCoordinator
from pathlib import Path

coordinator = InputCoordinator()

# Search-based
urls = await coordinator.get_urls_from_search(
    search_term="Software companies",
    num_results=5
)

# CSV-based
urls = await coordinator.get_urls_from_csv(
    csv_file_path=Path("companies.csv")
)
```

**Returns**:
```python
List[{
    "url": str,
    "company": str  # Optional, from CSV
}]
```

### ReportGenerator

Generate reports from analyses.

```python
from report_generator import ReportGenerator

generator = ReportGenerator()

# Individual site report
report_path = generator.generate_site_report(analysis, crawl_data)

# Aggregate report
excel_path, df = generator.generate_aggregate_report(
    analyses=analyses,
    search_term="Optional search term"
)
```

## Configuration

### Settings

Access configuration:

```python
from config import settings

# LLM configuration
model = settings.llm_model
api_key = settings.openai_api_key

# Crawl settings
max_depth = settings.max_crawl_depth
timeout = settings.crawl_timeout

# Output directories
output_dir = settings.output_dir
reports_dir = settings.reports_dir

# Get LiteLLM parameters
llm_params = settings.get_litellm_params()
```

### Environment Variables

Set in `.env` file:

```bash
# LLM Provider (choose one)
OPENAI_API_KEY=sk-...
AZURE_API_KEY=...
AZURE_API_BASE=https://...
ANTHROPIC_API_KEY=...

# Model selection
LLM_MODEL=gpt-4-turbo-preview

# Crawler settings
MAX_CRAWL_DEPTH=3
DEFAULT_SEARCH_RESULTS=5
CRAWL_TIMEOUT=30

# Directories
OUTPUT_DIR=./outputs
REPORTS_DIR=./reports
```

## Complete Example

```python
import asyncio
from pathlib import Path
from orchestrator import CrawlOrchestrator
from config import settings

async def main():
    # Check configuration
    if not settings.openai_api_key:
        print("❌ No API key configured")
        return
    
    print(f"Using model: {settings.llm_model}")
    
    # Create orchestrator
    orchestrator = CrawlOrchestrator()
    
    # Method 1: Search-based
    print("\n📍 Running search-based crawl...")
    results = await orchestrator.run_search_based_crawl(
        search_term="Software development consultancy finland",
        num_results=5
    )
    
    if results["success"]:
        print(f"✅ Analyzed {results['num_companies']} companies")
        
        # Access results
        for analysis in results["analyses"]:
            print(f"\n{analysis.company_name}:")
            print(f"  Soft: {analysis.soft_values}")
            print(f"  Hard: {analysis.hard_values}")
            print(f"  Confidence: {analysis.confidence_score:.0%}")
        
        # Reports
        excel_path = results["reports"]["aggregate_excel"]
        print(f"\n📊 Excel report: {excel_path}")
    
    # Method 2: CSV-based
    print("\n📍 Running CSV-based crawl...")
    csv_path = Path("sample_companies.csv")
    
    if csv_path.exists():
        results = await orchestrator.run_csv_based_crawl(csv_path)
        
        if results["success"]:
            print(f"✅ Analyzed {results['num_companies']} companies")
            
            # Access DataFrame
            df = results["reports"]["aggregate_dataframe"]
            print("\nResults table:")
            print(df)

if __name__ == "__main__":
    asyncio.run(main())
```

## Error Handling

All functions handle errors gracefully:

```python
try:
    results = await orchestrator.run_search_based_crawl(
        search_term="test",
        num_results=5
    )
    
    if not results["success"]:
        print(f"Error: {results.get('error', 'Unknown')}")
    
except Exception as e:
    print(f"Unexpected error: {e}")
```

## Logging

The system uses `loguru` for logging:

```python
from loguru import logger

# Logs are automatically configured
# Check console for progress updates
logger.info("Custom log message")
```

## LiteLLM Integration

Direct LiteLLM usage:

```python
import litellm
from config import settings

# Make completion call
response = litellm.completion(
    model=settings.llm_model,
    messages=[{"role": "user", "content": "Hello"}],
    temperature=0.7,
    max_tokens=1000
)

result = response.choices[0].message.content
```

## Customization

### Custom Analyzer

```python
from analyzer import ValuesAnalyzer

class CustomAnalyzer(ValuesAnalyzer):
    async def _classify_values(self, values_text: str):
        # Custom classification logic
        soft_values = ["custom", "values"]
        hard_values = ["business", "metrics"]
        return soft_values, hard_values
```

### Custom Crawler

```python
from crawler import AIWebCrawler

class CustomCrawler(AIWebCrawler):
    async def _ai_select_links(self, page, url, soup):
        # Custom link selection logic
        links = ["https://example.com/about"]
        return links
```

## Testing

Run the example to test installation:

```bash
python orchestrator.py
```

Or test individual components:

```python
import asyncio
from crawler import crawl_single_site

async def test():
    data = await crawl_single_site("https://example.com")
    print(f"Crawled {len(data['pages_crawled'])} pages")

asyncio.run(test())
```

## Performance Tips

1. **Reduce crawl depth** for faster results:
   ```python
   settings.max_crawl_depth = 2
   ```

2. **Use fewer search results**:
   ```python
   num_results=3  # Instead of 5
   ```

3. **Adjust timeout** for slow sites:
   ```python
   settings.crawl_timeout = 60
   ```

4. **Use faster models**:
   ```bash
   LLM_MODEL=gpt-3.5-turbo  # Faster than GPT-4
   ```

## Rate Limits

Be aware of:
- **Google Search**: May rate-limit after many searches
- **LLM API**: Check your provider's rate limits
- **Website requests**: Some sites may block too many requests

## Support

For issues:
1. Check logs in console
2. Verify `.env` configuration
3. Test with single company first
4. Check `EXAMPLE_USAGE.md` for troubleshooting
