# Architecture Diagrams

## System Architecture

```mermaid
graph TB
    subgraph "User Interface"
        UI[Streamlit Web App<br/>app.py]
    end
    
    subgraph "Input Layer"
        Search[Search Handler<br/>DuckDuckGo API]
        CSV[CSV Handler<br/>pandas]
        IC[Input Coordinator<br/>input_handler.py]
    end
    
    subgraph "Core Pipeline"
        Orch[Orchestrator<br/>orchestrator.py]
    end
    
    subgraph "Crawling Layer"
        Crawler[AI Web Crawler<br/>crawler.py]
        PW[Playwright<br/>Browser Automation]
        BS[BeautifulSoup4<br/>HTML Parser]
    end
    
    subgraph "AI Analysis Layer"
        Analyzer[Values Analyzer<br/>analyzer.py]
        LLM[LiteLLM<br/>GPT-4/Claude/etc]
    end
    
    subgraph "Output Layer"
        RG[Report Generator<br/>report_generator.py]
        MD[Markdown Reports]
        Excel[Excel/CSV Files]
    end
    
    subgraph "Configuration"
        Config[config.py<br/>Pydantic Settings]
        Env[.env<br/>API Keys]
    end
    
    UI --> IC
    IC --> Search
    IC --> CSV
    IC --> Orch
    Orch --> Crawler
    Crawler --> PW
    Crawler --> BS
    Crawler --> Analyzer
    Analyzer --> LLM
    Analyzer --> RG
    RG --> MD
    RG --> Excel
    Config --> Orch
    Env --> Config
    
    style UI fill:#e1f5ff
    style Orch fill:#fff4e1
    style Crawler fill:#f0e1ff
    style Analyzer fill:#e1ffe1
    style RG fill:#ffe1e1
```

## Data Flow Pipeline

```mermaid
flowchart LR
    Start([User Input]) --> Choice{Input Type?}
    
    Choice -->|Search Term| Search[Google Search<br/>Get Top N URLs]
    Choice -->|CSV File| CSV[Parse CSV<br/>Extract URLs]
    
    Search --> URLs[List of URLs]
    CSV --> URLs
    
    URLs --> Loop{For Each URL}
    
    Loop --> Crawl[AI Web Crawler]
    Crawl --> Navigate[1. Open Homepage]
    Navigate --> Analyze1[2. AI Reads Content]
    Analyze1 --> Select[3. AI Selects<br/>Relevant Links]
    Select --> Visit[4. Visit 3-8 Pages]
    Visit --> Extract[5. Extract All Text]
    
    Extract --> AIAnalysis[AI Values Analysis]
    AIAnalysis --> Classify[Classify Values:<br/>Soft vs Hard]
    Classify --> Summary[Generate Summary]
    
    Summary --> More{More URLs?}
    More -->|Yes| Loop
    More -->|No| Reports
    
    Reports[Generate Reports]
    Reports --> Individual[Individual<br/>Company Reports]
    Reports --> Aggregate[Aggregate<br/>Excel/CSV]
    Reports --> Stats[Summary<br/>Statistics]
    
    Individual --> End([Finished])
    Aggregate --> End
    Stats --> End
    
    style Start fill:#90EE90
    style End fill:#FFB6C1
    style Crawl fill:#87CEEB
    style AIAnalysis fill:#DDA0DD
    style Reports fill:#F0E68C
```

## Tech Stack Layers

```mermaid
graph TB
    subgraph "Frontend Layer"
        ST[Streamlit 1.28+<br/>streamlit-aggrid 0.3.4+]
    end
    
    subgraph "Orchestration Layer"
        PY[Python 3.13<br/>asyncio]
        LOG[Loguru 0.7+<br/>Logging]
    end
    
    subgraph "AI/LLM Layer"
        LITE[LiteLLM 1.25+<br/>Multi-Provider Support]
        OAI[OpenAI 1.10+]
        TIK[Tiktoken<br/>Token Management]
    end
    
    subgraph "Web Scraping Layer"
        PW[Playwright 1.40+<br/>Browser Automation]
        BS[BeautifulSoup4 4.12+<br/>HTML Parsing]
        LXML[lxml 5.0+<br/>XML Processing]
        HTTP[httpx 0.25+<br/>HTTP Client]
    end
    
    subgraph "Search Layer"
        DDG[DuckDuckGo Search 9.0+<br/>Web Search API]
    end
    
    subgraph "Data Processing Layer"
        PD[Pandas 2.0+<br/>Data Analysis]
        NP[NumPy 1.24+<br/>Numerical Computing]
        XL[OpenPyXL 3.1+<br/>Excel Files]
    end
    
    subgraph "Config & Validation Layer"
        PYD[Pydantic 2.5+<br/>Data Validation]
        ENV[python-dotenv 1.0+<br/>Environment Config]
    end
    
    subgraph "Report Generation Layer"
        J2[Jinja2 3.1+<br/>Templates]
        MK[Markdown 3.5+<br/>Markdown Processing]
        TAB[Tabulate 0.9+<br/>Table Formatting]
    end
    
    subgraph "Container Layer"
        DOC[Docker<br/>Containerization]
        COMP[Docker Compose<br/>Orchestration]
    end
    
    ST --> PY
    PY --> LITE
    PY --> PW
    PY --> DDG
    PY --> PD
    LITE --> OAI
    LITE --> TIK
    PW --> BS
    PW --> LXML
    PW --> HTTP
    PD --> NP
    PD --> XL
    PYD --> ENV
    PY --> J2
    J2 --> MK
    J2 --> TAB
    PY --> LOG

    DOC --> COMP
    
    style ST fill:#FF6B6B
    style LITE fill:#4ECDC4
    style PW fill:#45B7D1
    style PD fill:#96CEB4
    style DOC fill:#DDA15E
```

## Component Interaction

```mermaid
sequenceDiagram
    participant User
    participant Streamlit
    participant Orchestrator
    participant InputHandler
    participant Crawler
    participant Analyzer
    participant ReportGen
    
    User->>Streamlit: Enter Search/Upload CSV
    Streamlit->>Orchestrator: Start Pipeline
    Orchestrator->>InputHandler: Get URLs
    InputHandler-->>Orchestrator: List of URLs
    
    loop For Each URL
        Orchestrator->>Crawler: Crawl Website
        Crawler->>Crawler: AI Navigation
        Crawler-->>Orchestrator: Raw Content
        
        Orchestrator->>Analyzer: Analyze Values
        Analyzer->>Analyzer: LLM Classification
        Analyzer-->>Orchestrator: Structured Analysis
    end
    
    Orchestrator->>ReportGen: Generate Reports
    ReportGen-->>Orchestrator: Files Created
    Orchestrator-->>Streamlit: Results Ready
    Streamlit-->>User: Display & Download
```

## Deployment Architecture

```mermaid
graph TB
    subgraph "Development Environment"
        Dev[Local Development<br/>Python venv]
        Git[Git Repository]
    end
    
    subgraph "Docker Container"
        Base[Python 3.13-slim]
        App[Application Code]
        Deps[Dependencies]
        Browser[Chromium Browser]
    end
    
    subgraph "Runtime"
        Stream[Streamlit Server<br/>Port 8501]
        Files[Volume Mounts<br/>outputs/ reports/]
    end
    
    subgraph "External Services"
        LLM[LLM Provider APIs<br/>OpenAI/Azure/Anthropic]
        Search[DuckDuckGo API]
    end
    
    Dev --> Git
    Git --> Base
    Base --> App
    Base --> Deps
    Base --> Browser
    App --> Stream
    Stream --> Files
    Stream --> LLM
    Stream --> Search
    
    style Dev fill:#E8F8F5
    style Base fill:#FEF9E7
    style Stream fill:#FCF3CF
    style LLM fill:#FADBD8
```

---

## Usage Notes

These diagrams can be:
1. **Viewed on GitHub** - Automatically rendered in markdown files
2. **Exported to Images** - Use Mermaid Live Editor (https://mermaid.live/)
3. **Embedded in Presentations** - Copy SVG/PNG exports
4. **Used in Documentation** - Supports most modern markdown viewers

### To Export as Image:
1. Go to https://mermaid.live/
2. Paste the mermaid code
3. Click "Export" → Choose PNG/SVG
4. Use in your presentation

