# Troubleshooting Guide

Common issues and their solutions.

## Installation Issues

### "Python version too old"
**Problem**: Python 3.8 or earlier  
**Solution**: 
```bash
# macOS (using Homebrew)
brew install python@3.11

# Or download from python.org
```

### "pip: command not found"
**Problem**: pip not installed  
**Solution**:
```bash
python3 -m ensurepip --upgrade
```

### "playwright: command not found"
**Problem**: Playwright CLI not in PATH  
**Solution**:
```bash
# Activate virtual environment first
source venv/bin/activate
# Then install browsers
python -m playwright install chromium
```

### "Permission denied: ./setup.sh"
**Problem**: Setup script not executable  
**Solution**:
```bash
chmod +x setup.sh
./setup.sh
```

## Configuration Issues

### "No API key found"
**Problem**: .env file not configured  
**Solution**:
```bash
# Create .env from example
cp .env.example .env

# Edit with your key
nano .env
# Add: OPENAI_API_KEY=sk-your-actual-key

# Restart the app
streamlit run app.py
```

### "API key invalid"
**Problem**: Wrong API key format  
**Solution**:
- OpenAI keys start with `sk-`
- Azure keys are 32 characters
- Check for extra spaces or quotes
- Don't include quotes in .env:
  ```bash
  # Wrong
  OPENAI_API_KEY="sk-..."
  
  # Right
  OPENAI_API_KEY=sk-...
  ```

### "Rate limit exceeded"
**Problem**: Too many API calls  
**Solution**:
- Wait a few minutes
- Reduce number of results
- Check your API quota
- Use a different model (gpt-3.5-turbo is cheaper)

## Runtime Issues

### "Address already in use (port 8501)"
**Problem**: Streamlit already running  
**Solution**:
```bash
# Find and kill the process
lsof -ti:8501 | xargs kill -9

# Or use a different port
streamlit run app.py --server.port 8502
```

### "No results found" (Search-based)
**Problem**: Google search blocked or no results  
**Solutions**:
1. **Check internet connection**
2. **Try different search term**:
   ```
   # Too broad
   "companies"
   
   # Better
   "software consultancy helsinki"
   ```
3. **Reduce number of results**: Try 3 instead of 10
4. **Use CSV method instead**

### "Error reading CSV"
**Problem**: CSV format incorrect  
**Solution**:
- Download sample CSV to see format
- Required column: `url` or `URL` or `website`
- Optional column: `company` or `name`
- Example:
  ```csv
  company,url
  Example Corp,https://example.com
  Test Inc,https://test.com
  ```

### "Crawl timeout"
**Problem**: Website too slow or unreachable  
**Solutions**:
1. **Increase timeout** in .env:
   ```bash
   CRAWL_TIMEOUT=60  # seconds
   ```
2. **Check website is accessible**:
   ```bash
   curl -I https://example.com
   ```
3. **Skip problematic sites**: Remove from CSV or ignore errors

### "Low confidence scores"
**Problem**: AI couldn't find clear values  
**Why**: Some companies don't have explicit values sections  
**This is normal**: The system infers what it can  
**Not a bug**: Check individual reports for details

### "Module not found" errors
**Problem**: Dependencies not installed or venv not activated  
**Solution**:
```bash
# Activate virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt

# For specific module
pip install <module-name>
```

## Browser Issues

### "Playwright browser not installed"
**Problem**: Chromium not installed  
**Solution**:
```bash
# With venv activated
playwright install chromium

# If that fails, full install
playwright install
```

### "Browser crashes"
**Problem**: Insufficient memory or browser issue  
**Solutions**:
1. Close other applications
2. Reduce `max_pages` in code
3. Restart your computer
4. Try headless mode (already default)

## Performance Issues

### "Takes too long"
**Problem**: Each company takes 1-3 minutes  
**Expected**: 5 companies = 5-15 minutes total  
**Not a bug**: AI navigation is thorough  
**Solutions**:
1. **Reduce crawl depth**:
   ```bash
   # In .env
   MAX_CRAWL_DEPTH=2
   ```
2. **Use fewer results**: 3 instead of 10
3. **Be patient**: Watch logs for progress

### "Memory usage high"
**Problem**: Browser processes use RAM  
**Expected**: Playwright needs memory  
**Solutions**:
1. Close other applications
2. Process one company at a time
3. Increase swap space (advanced)

### "Disk space full"
**Problem**: Logs or cache filling disk  
**Solution**:
```bash
# Clean up Playwright cache
rm -rf ~/.cache/ms-playwright

# Clean up Python cache
find . -type d -name __pycache__ -exec rm -rf {} +
```

## Results Issues

### "No values identified"
**Problem**: AI couldn't extract values  
**Reasons**:
- Website has no values section
- Content is behind login
- Content is in images/PDFs
- Website is in foreign language
**Not a bug**: Check individual report for extracted text

### "Wrong company name"
**Problem**: AI extracted wrong name  
**Solutions**:
1. **Use CSV with company names**:
   ```csv
   company,url
   Correct Name,https://example.com
   ```
2. **Edit results manually** (it's a prototype)

### "Values seem wrong"
**Problem**: Soft/hard classification unclear  
**Note**: Classification is subjective  
**Example**: "Innovation" could be soft or hard depending on context  
**Check**: Read the values_text in individual reports

## Logging & Debugging

### Enable verbose logging

```python
# At top of any .py file
from loguru import logger
import sys

logger.remove()
logger.add(sys.stderr, level="DEBUG")
```

### Check what's happening

```bash
# Run with verbose output
python orchestrator.py

# Or for web app
streamlit run app.py --logger.level=debug
```

### Save logs to file

```python
# In config.py or any file
from loguru import logger

logger.add("debug.log", level="DEBUG")
```

## LiteLLM Issues

### "Invalid model name"
**Problem**: Model not recognized  
**Solutions**:
- Check model name: https://docs.litellm.ai/docs/providers
- Examples:
  - OpenAI: `gpt-4-turbo-preview`, `gpt-3.5-turbo`
  - Azure: `azure/gpt-4`
  - Anthropic: `claude-3-opus-20240229`

### "Provider not supported"
**Problem**: API keys for wrong provider  
**Solution**: Match API key to model:
```bash
# For OpenAI models
OPENAI_API_KEY=sk-...
LLM_MODEL=gpt-4-turbo-preview

# For Azure models
AZURE_API_KEY=...
AZURE_API_BASE=...
LLM_MODEL=azure/gpt-4

# For Anthropic models
ANTHROPIC_API_KEY=...
LLM_MODEL=claude-3-opus-20240229
```

## Still Having Issues?

### 1. Check the logs
Look at terminal output for error messages

### 2. Test components individually

```python
# Test crawler
python -c "from crawler import *; print('Crawler OK')"

# Test analyzer
python -c "from analyzer import *; print('Analyzer OK')"

# Test LiteLLM
python -c "import litellm; print('LiteLLM OK')"
```

### 3. Verify environment

```bash
# Python version
python3 --version

# Packages installed
pip list | grep -E 'litellm|playwright|streamlit'

# Virtual environment active?
which python  # Should show venv path
```

### 4. Fresh start

```bash
# Remove virtual environment
rm -rf venv

# Remove cache
find . -type d -name __pycache__ -exec rm -rf {} +
rm -rf .playwright

# Run setup again
./setup.sh
```

### 5. Minimal test

```python
# test.py
import asyncio
from crawler import crawl_single_site

async def test():
    print("Testing crawler...")
    data = await crawl_single_site("https://example.com")
    print(f"✅ Crawled {len(data.get('pages_crawled', []))} pages")

if __name__ == "__main__":
    asyncio.run(test())
```

```bash
python test.py
```

## Common Error Messages

### "JSONDecodeError"
**Cause**: LLM returned invalid JSON  
**Fix**: Already handled with fallback logic  
**Action**: Check logs, might need to retry

### "TimeoutError"
**Cause**: Website took too long to load  
**Fix**: Increase `CRAWL_TIMEOUT` in .env  
**Action**: Skip slow sites or be patient

### "Connection refused"
**Cause**: Website blocking requests  
**Fix**: Nothing you can do  
**Action**: Skip that website

### "429 Too Many Requests"
**Cause**: Rate limit hit  
**Fix**: Wait, reduce requests, check quota  
**Action**: Slow down, use CSV with fewer sites

## Getting Help

1. **Read documentation**:
   - README.md
   - EXAMPLE_USAGE.md
   - API_DOCS.md

2. **Check logs**: Console output is very informative

3. **Test with simple example**: Use 1-2 companies first

4. **Verify API key**: Test with OpenAI playground or similar

5. **Google the error**: Many are common Python issues

## Prevention Tips

- ✅ Always activate venv before running
- ✅ Start with small tests (2-3 companies)
- ✅ Check logs regularly
- ✅ Keep dependencies updated: `pip install --upgrade -r requirements.txt`
- ✅ Don't commit .env to git (already in .gitignore)
- ✅ Test API key before big runs
- ✅ Use CSV for reproducible results

---

**Remember**: This is a learning prototype. Some rough edges are expected!
