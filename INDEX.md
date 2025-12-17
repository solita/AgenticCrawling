# 🤖 AI-Assisted Web Crawling Platform
**Bootcamp Project - Complete Package**

Welcome! This is a complete AI-powered web crawling platform for analyzing company values.

---

## 🚀 **START HERE**

### New User? Follow These Steps:

1. **📖 Read This First**: [QUICKSTART.md](QUICKSTART.md) (5 minutes)
2. **⚙️ Setup**: Run `./setup.sh` and add your API key to `.env`
3. **🎯 Try Example**: Run `python orchestrator.py`
4. **🌐 Use Web UI**: Run `streamlit run app.py`

---

## 📚 Documentation Index

### Essential Reading
- **[QUICKSTART.md](QUICKSTART.md)** - Get running in 5 minutes ⭐
- **[README.md](README.md)** - Complete documentation
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - What was built and why

### Tutorials & Examples
- **[EXAMPLE_USAGE.md](EXAMPLE_USAGE.md)** - Detailed walkthrough of the example use case
- **[sample_companies.csv](sample_companies.csv)** - Sample CSV file for testing

### Reference
- **[API_DOCS.md](API_DOCS.md)** - Developer API reference
- **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** - Common issues and solutions

### Setup & Configuration
- **[setup.sh](setup.sh)** - Automated setup script
- **[.env.example](.env.example)** - Configuration template
- **[requirements.txt](requirements.txt)** - Python dependencies

---

## 🎯 What This Does

This platform analyzes company websites using AI to:

✅ **Intelligently crawl** websites (AI decides where to navigate)  
✅ **Extract values** from company content  
✅ **Classify** values as soft (culture) or hard (business)  
✅ **Generate reports** in Excel, CSV, and Markdown formats

### Two Ways to Use It:

1. **🔍 Search-Based**: Enter "Software consultancy Finland" → Get top 5 analyzed
2. **📄 CSV-Based**: Upload CSV with URLs → Get all analyzed

---

## 📁 Project Structure

```
ai-web-crawler-bootcamp/
│
├── 📱 APPLICATION FILES
│   ├── app.py                    # Web interface (Streamlit)
│   ├── orchestrator.py           # Main coordinator
│   ├── crawler.py                # AI web crawler
│   ├── analyzer.py               # Values extraction
│   ├── input_handler.py          # Search & CSV handling
│   ├── report_generator.py       # Report creation
│   └── config.py                 # Configuration
│
├── 📖 DOCUMENTATION
│   ├── INDEX.md                  # This file - start here!
│   ├── QUICKSTART.md            # 5-minute setup ⭐
│   ├── README.md                # Full documentation
│   ├── PROJECT_SUMMARY.md       # Overview & architecture
│   ├── EXAMPLE_USAGE.md         # Detailed tutorial
│   ├── API_DOCS.md              # Developer reference
│   └── TROUBLESHOOTING.md       # Problem solving
│
├── ⚙️ CONFIGURATION
│   ├── requirements.txt         # Python packages
│   ├── .env.example             # Config template
│   ├── .gitignore              # Git ignore rules
│   └── setup.sh                # Automated setup
│
├── 📊 SAMPLE DATA
│   └── sample_companies.csv     # Example CSV
│
└── 📂 OUTPUT (created on run)
    ├── outputs/                 # Temporary files
    └── reports/                 # Generated reports
```

---

## 🎓 Learning Path

### For End Users (No Coding)
1. [QUICKSTART.md](QUICKSTART.md) - Setup and first run
2. [EXAMPLE_USAGE.md](EXAMPLE_USAGE.md) - Detailed walkthrough
3. [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - If issues arise

### For Developers
1. [README.md](README.md) - Architecture overview
2. [API_DOCS.md](API_DOCS.md) - Programmatic usage
3. [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - Technical details
4. Source code - Well-commented

### For Bootcamp Demo
1. [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - Requirements coverage
2. [EXAMPLE_USAGE.md](EXAMPLE_USAGE.md) - Demo walkthrough
3. [README.md](README.md) - Technical explanation

---

## ⚡ Quick Commands

```bash
# Setup (first time only)
./setup.sh

# Edit configuration
nano .env

# Run example use case
python orchestrator.py

# Start web interface
streamlit run app.py

# Test installation
python -c "import litellm, playwright, streamlit; print('✅ Ready!')"
```

---

## 🎯 Example Use Case

**Goal**: Analyze how Finnish software consultancies describe their values

**Input**: Search term = "Software development consultancy finland"

**Output**: Excel table with:
- Company names and websites
- Extracted values
- Classification: Soft (culture) vs Hard (business)
- Summary analysis

**Runtime**: ~5-15 minutes for 5 companies

**Location**: See [EXAMPLE_USAGE.md](EXAMPLE_USAGE.md)

---

## 🔑 Key Features

### 1. AI-Powered Navigation
- Not just HTML scraping
- AI decides which links to follow
- Finds relevant pages automatically

### 2. Intelligent Analysis
- Extracts values using LLM
- Classifies as soft/hard
- Generates insights

### 3. Multiple Input Methods
- Search-based (Google)
- CSV upload

### 4. Comprehensive Reports
- Individual site reports
- Aggregate Excel table
- Summary statistics

### 5. LiteLLM Integration ⭐
- Works with OpenAI, Azure, Anthropic, etc.
- Easy to switch providers
- Unified interface

---

## 📋 Requirements Checklist

Built for Agentic AI Bootcamp. Requirements met:

- [x] AI-assisted web crawling (not just HTML fetching)
- [x] Intelligent navigation using AI
- [x] Site-specific reports with values analysis
- [x] Search-term based input
- [x] CSV list-based input
- [x] Values classified as soft/hard
- [x] Aggregate results table
- [x] Example use case implemented
- [x] LiteLLM integration (recommended)
- [x] User-friendly interface
- [x] Comprehensive documentation

---

## 🛠️ Technology Stack

- **Python 3.9+** - Core language
- **Streamlit** - Web interface
- **Playwright** - Browser automation
- **LiteLLM** - Unified LLM access ⭐
- **BeautifulSoup** - HTML parsing
- **Pandas** - Data handling
- **Jinja2** - Report templates

---

## 📊 Expected Results

After running the example:

### Results Table (Excel/CSV)
| Company | Soft Values | Hard Values | Orientation |
|---------|-------------|-------------|-------------|
| Company A | Trust, Openness | Innovation, Quality | Balanced |
| Company B | Caring, Empathy | Efficiency, Results | Business-Focused |
| Company C | Collaboration | Excellence | People-Focused |

### Individual Reports
- Detailed markdown per company
- Found in `./reports/` directory

### Summary Statistics
- Common values across companies
- Industry trends
- Distribution analysis

---

## 🐛 Troubleshooting

**Quick Fixes:**

| Problem | Solution |
|---------|----------|
| No API key | Edit `.env` with your key |
| Import errors | `pip install -r requirements.txt` |
| Browser missing | `playwright install chromium` |
| Port in use | Use `--server.port 8502` |
| Slow performance | Reduce number of results |

**Detailed Help**: See [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

---

## 🎯 Bootcamp Demonstration

To demo this project:

1. **Explain the problem**: Manual values analysis is time-consuming
2. **Show the solution**: AI-powered automation
3. **Run live demo**: "Software consultancy Finland" example
4. **Walk through results**: Excel table with classifications
5. **Explain AI navigation**: How it finds relevant pages
6. **Discuss LiteLLM**: Provider flexibility
7. **Show code quality**: Modular, documented, production-ready

---

## 📈 What's Next?

After getting familiar:

1. ✅ Try different search terms
2. ✅ Upload your own CSV
3. ✅ Experiment with settings in `.env`
4. ✅ Read the source code (well-commented)
5. ✅ Extend functionality (it's modular!)

---

## 🤝 Contributing & Learning

This is a bootcamp learning project:

- ✅ Fork and experiment
- ✅ Try different providers via LiteLLM
- ✅ Add your own analysis features
- ✅ Share your results
- ✅ Learn from the code

---

## 📝 Documentation Quick Reference

| Document | When to Read |
|----------|--------------|
| [QUICKSTART.md](QUICKSTART.md) | First time setup |
| [README.md](README.md) | Understanding the system |
| [EXAMPLE_USAGE.md](EXAMPLE_USAGE.md) | Running your first analysis |
| [API_DOCS.md](API_DOCS.md) | Writing code |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | Technical overview |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | When problems occur |

---

## 🎉 Ready to Start?

1. **Run setup**: `./setup.sh`
2. **Add API key**: Edit `.env`
3. **Try it**: `streamlit run app.py`
4. **Learn more**: Read the docs!

---

## 📧 Support

- Check documentation files above
- Read inline code comments
- Review console logs
- Test with small examples first

---

## ✨ Project Status

**Status**: ✅ **COMPLETE & READY**

- All features implemented
- Fully documented
- Tested and working
- Ready for bootcamp demo

---

**Built for**: Agentic AI Bootcamp  
**Purpose**: Learning prototype for AI-powered web analysis  
**Version**: 1.0 - Bootcamp Edition  
**Date**: December 2025

---

**🚀 Get Started Now**: [QUICKSTART.md](QUICKSTART.md)
