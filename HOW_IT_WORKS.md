# How the AI Web Crawler Works - Detailed Explanation

## 🎯 Overview

This tool analyzes company websites to extract and classify their values. Let me explain exactly how it produces the results you see.

---

## 📊 The Complete Process (Step-by-Step)

### **Step 1: Getting Company Websites**

**You provide input in one of two ways:**

#### Option A: Search-Based
```
You type: "Software development consultancy finland"
Number of results: 5
```

**What happens:**
1. System searches Google for your term
2. Gets top 5 URLs (e.g., company1.com, company2.com, etc.)
3. Filters out social media, job boards
4. You get a list of actual company websites

#### Option B: CSV Upload
```csv
company,url
Example Corp,https://example.com
Test Inc,https://test-company.com
```

**What happens:**
1. System reads your CSV file
2. Extracts all URLs
3. Validates they're proper websites
4. Proceeds with those exact URLs

---

### **Step 2: AI-Powered Web Crawling** 🤖

**This is where the "AI magic" happens!**

For EACH company website, the system does this:

#### 2a. Open Website Like a Real Browser
```python
# Not just fetching HTML, actually rendering the page
Browser opens → Loads JavaScript → Waits for content
```

**Example:**
- Opens `https://example-company.com`
- Waits for page to fully load (2 seconds)
- Captures ALL content (not just raw HTML)

#### 2b. Read and Understand the Homepage
```python
# AI reads the page content
Content: "Welcome to Example Corp. We value innovation, 
         collaboration, and customer success..."
```

#### 2c. AI Decides Where to Go Next
**This is the intelligent navigation part!**

The AI looks at all links on the page:
```
Available links:
- /about-us
- /services  
- /team
- /contact
- /blog/latest-news
- /careers
```

**AI thinks:** 
> "I need to find company values. The 'About Us' and 'Team' 
> pages are most likely to have that information. I'll skip 
> 'Blog' and 'Contact' as they're less relevant."

**AI picks top 3 most relevant links:**
1. `/about-us` (most likely to have values)
2. `/team` (might mention culture/values)
3. `/company/mission` (if it exists)

#### 2d. Visit Each Selected Page
```python
For each important link:
  1. Navigate to the page
  2. Wait for it to load
  3. Extract all text content
  4. Store it for analysis
  
Total pages per company: ~3-8 pages
```

**Example journey:**
```
Homepage → About Us → Our Values → Team & Culture
```

#### 2e. Collect All Content
```python
Accumulated content from all pages:
"Example Corp was founded in 2010... We believe in 
innovation, transparency, and customer success. Our 
team values collaboration, trust, and continuous 
learning. We strive for excellence in everything..."
```

---

### **Step 3: AI Extracts Company Values** 🧠

Now the AI analyzes all the collected content:

#### 3a. Find the Company Name
```python
AI looks at: Page titles, domain name, content
Result: "Example Corp"
```

#### 3b. Extract Values Section
**AI prompt to LLM:**
```
"Find the text where this company describes their values, 
mission, vision, or principles.

Content: [All the crawled content]

Extract ONLY the relevant text about values."
```

**AI Response:**
```
"Example Corp values innovation, transparency, and 
customer success. We believe in collaborative teamwork, 
building trust with clients, and continuous learning. 
We strive for excellence and efficiency in all projects."
```

---

### **Step 4: Classify Values as Soft or Hard** 🎯

This is how the system categorizes values:

#### 4a. AI Gets Instructions
**AI prompt:**
```
Analyze these values and classify them:

SOFT VALUES (people/culture):
- Examples: Trust, Collaboration, Transparency, Caring, 
  Openness, Work-life balance, Diversity, Respect

HARD VALUES (business/performance):
- Examples: Innovation, Efficiency, Excellence, Results,
  Quality, Growth, Accountability, Competitiveness

Company values: "innovation, transparency, customer success,
collaborative teamwork, trust, continuous learning, excellence,
efficiency"

Return as JSON:
{
  "soft_values": [...],
  "hard_values": [...]
}
```

#### 4b. AI Analyzes and Classifies
**AI thinks:**
```
- "Innovation" → Hard (business/performance oriented)
- "Transparency" → Soft (people/culture oriented)
- "Customer success" → Hard (business goal)
- "Collaborative teamwork" → Soft (culture)
- "Trust" → Soft (people relationship)
- "Continuous learning" → Soft (people development)
- "Excellence" → Hard (performance standard)
- "Efficiency" → Hard (business metric)
```

**AI Response:**
```json
{
  "soft_values": [
    "Transparency",
    "Collaborative teamwork", 
    "Trust",
    "Continuous learning"
  ],
  "hard_values": [
    "Innovation",
    "Customer success",
    "Excellence",
    "Efficiency"
  ]
}
```

---

### **Step 5: Generate Analysis Summary** 📝

#### 5a. Calculate Orientation
```python
Soft values count: 4
Hard values count: 4
Total: 8

Soft ratio: 4/8 = 50%

If > 60% soft → "People-Focused"
If < 40% soft → "Business-Focused"
If 40-60% → "Balanced"

Result: "Balanced"
```

#### 5b. Create Summary
```python
"Example Corp appears to be balanced between culture 
and performance, emphasizing Transparency, Innovation, 
Customer success."
```

#### 5c. Calculate Confidence Score
```python
Factors:
- Has substantial content (>500 chars): +0.5
- Found soft values: +0.2
- Found hard values: +0.2
- Total values ≥ 5: +0.1

Confidence: 100% (or 1.0)
```

---

### **Step 6: Create the Results Table** 📊

For ALL companies analyzed, the system combines results:

```python
Company A: 4 soft, 4 hard → Balanced
Company B: 2 soft, 6 hard → Business-Focused
Company C: 6 soft, 2 hard → People-Focused
```

**Creates Excel/CSV table:**

| Company | Website | Soft Values | Hard Values | Orientation | Summary |
|---------|---------|-------------|-------------|-------------|---------|
| Example Corp | example.com | Transparency, Trust, Collaboration, Learning | Innovation, Excellence, Efficiency, Customer success | Balanced | Balanced company... |
| Tech Inc | techinc.com | Caring, Openness | Results, Quality, Speed, Innovation, Growth, Excellence | Business-Focused | Performance-driven... |

---

## 🔍 Real Example Walkthrough

Let's trace ONE company through the entire process:

### Input
```
Search: "Software consultancy Helsinki"
```

### Process

**1. Search finds:** `https://example-consultancy.fi`

**2. AI Crawling:**
```
Opens homepage → Sees links:
- /about
- /services  
- /values
- /team

AI picks: /about, /values, /team (most relevant)

Crawls these 4 pages total
```

**3. Content collected:**
```
"Example Consultancy was founded in 2015. We are 
committed to customer satisfaction and technical 
excellence. Our team values open communication, 
mutual trust, and continuous improvement. We 
believe in work-life balance and sustainable growth."
```

**4. AI extracts values:**
```
Values text: "customer satisfaction, technical 
excellence, open communication, mutual trust, 
continuous improvement, work-life balance, 
sustainable growth"
```

**5. AI classifies:**
```python
Soft: [
  "Open communication",
  "Mutual trust", 
  "Work-life balance"
]

Hard: [
  "Customer satisfaction",
  "Technical excellence",
  "Continuous improvement",
  "Sustainable growth"
]
```

**6. Generates result:**
```
Orientation: Balanced (3 soft, 4 hard)
Confidence: 90%
Summary: "Balanced between culture and performance"
```

---

## 💡 Why Different Companies Get Different Results?

### High Confidence (90-100%)
- Website clearly states values
- Has dedicated "Values" or "Mission" page
- Explicitly lists what they believe in

**Example:** 
```
"Our values are: Trust, Innovation, Excellence, Collaboration"
```
→ Easy for AI to extract and classify

### Medium Confidence (60-80%)
- Values mentioned but not explicitly listed
- Scattered across multiple pages
- Requires inference

**Example:**
```
"We work collaboratively with clients to deliver 
innovative solutions efficiently."
```
→ AI infers: Collaboration (soft), Innovation (hard), Efficiency (hard)

### Low Confidence (40-60%)
- No clear values section
- Very corporate/generic language
- Limited content

**Example:**
```
"We provide quality services."
```
→ AI can only infer: Quality (hard)

---

## 🤔 Common Questions

### Q: Why does it take so long?
**A:** For EACH company:
- Opens browser (5-10 seconds)
- Loads 3-8 pages (10-30 seconds)
- AI analyzes content (10-20 seconds)
- **Total per company: 1-3 minutes**
- **5 companies: 5-15 minutes**

### Q: Why are some values classified differently than I'd expect?
**A:** The AI considers context:
- "Innovation" could be soft (creative culture) or hard (business goal)
- The surrounding text determines classification
- It's somewhat subjective - even humans might disagree!

### Q: What if a company has no clear values?
**A:** 
- AI will extract what it can from general content
- Confidence score will be lower (40-60%)
- Still provides best-effort analysis
- This is normal - not all companies publish values

### Q: Can I see what the AI actually saw?
**A:** Yes! Check the individual reports in `./reports/` folder:
- Shows extracted text
- Full crawl data
- Page-by-page breakdown

---

## 🎓 The AI Parts Explained

### 1. **AI Navigation** (Step 2c)
```python
# LLM decides which links to follow
Prompt: "Which links are most relevant for finding 
        company values?"
Response: ["/about", "/values", "/team"]
```

### 2. **AI Value Extraction** (Step 3b)
```python
# LLM finds values in text
Prompt: "Extract the company values from this content"
Response: "innovation, trust, excellence..."
```

### 3. **AI Classification** (Step 4b)
```python
# LLM categorizes values
Prompt: "Classify these as soft or hard values"
Response: {"soft": [...], "hard": [...]}
```

**Why it's "Agentic AI":**
- AI makes **decisions** (which pages to visit)
- AI performs **tasks** (extraction, classification)
- AI works **autonomously** (you just provide URL)

---

## 🛠️ Technical Note: LiteLLM

The system uses **LiteLLM** for all AI operations:

```python
# One interface, multiple providers
litellm.completion(
    model="gpt-4-turbo-preview",  # or "claude-3-opus" or "azure/gpt-4"
    messages=[{"role": "user", "content": prompt}]
)
```

**Benefits:**
- Works with OpenAI, Azure, Anthropic, etc.
- Easy to switch providers
- Consistent interface

---

## 📁 Where to Find Results

After running, check these locations:

```
./reports/
├── CompanyA_20241213_143022.md        # Individual report
├── CompanyB_20241213_143055.md        # Individual report
├── aggregate_results_20241213.xlsx    # Main results table ⭐
├── aggregate_results_20241213.csv     # CSV version
└── aggregate_summary_20241213.md      # Summary stats
```

---

## 🎯 Summary

**In simple terms:**

1. **You give:** Company names or search term
2. **AI browses:** Websites like you would, reading pages
3. **AI finds:** Where companies talk about their values
4. **AI extracts:** The actual values mentioned
5. **AI classifies:** Soft (culture) vs Hard (business)
6. **You get:** Excel table with all results

**The intelligence:**
- Knows where to look (not random crawling)
- Understands context (what's a value vs what's not)
- Makes judgments (soft vs hard classification)
- Works autonomously (no human guidance needed)

---

Still have questions? 
- Check `TROUBLESHOOTING.md` for issues
- Read `API_DOCS.md` for technical details
- Look at `EXAMPLE_USAGE.md` for a tutorial
