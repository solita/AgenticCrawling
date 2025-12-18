"""
Streamlit Web Interface for AI-Assisted Web Crawling Platform
Provides user-friendly interface for both search and CSV-based crawling
"""
import streamlit as st
import asyncio
import sys
from pathlib import Path
import pandas as pd
from loguru import logger
from orchestrator import CrawlOrchestrator
from input_handler import CSVHandler
from config import settings

# Configure logger
logger.remove()
logger.add(sys.stderr, level="INFO")

# Page configuration
st.set_page_config(
    page_title="AI Web Crawler - Company Values Analysis",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        color: #0c5460;
    }
    .stProgress > div > div > div > div {
        background-color: #1f77b4;
    }
</style>
""", unsafe_allow_html=True)

def init_session_state():
    """Initialize session state variables"""
    if 'results' not in st.session_state:
        st.session_state.results = None
    if 'is_processing' not in st.session_state:
        st.session_state.is_processing = False

def display_header():
    """Display page header"""
    st.markdown('<div class="main-header">🤖 AI-Assisted Web Crawling Platform</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-header">Analyze company values using AI-powered web crawling</div>', 
        unsafe_allow_html=True
    )

def display_sidebar():
    """Display sidebar with configuration"""
    st.sidebar.title("⚙️ Configuration")
    
    st.sidebar.markdown("### LLM Settings")
    st.sidebar.info(f"**Model:** {settings.llm_model}")
    
    if settings.openai_api_key:
        st.sidebar.success("✅ API Key configured")
    else:
        st.sidebar.error("❌ No API key found")
        st.sidebar.markdown("""
        **Setup Required:**
        1. Copy `.env.example` to `.env`
        2. Add your API key
        3. Restart the app
        """)
    
    st.sidebar.markdown("### Crawl Settings")
    st.sidebar.write(f"Max Depth: {settings.max_crawl_depth}")
    st.sidebar.write(f"Timeout: {settings.crawl_timeout}s")
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### About")
    st.sidebar.info("""
    This tool uses AI to:
    - Navigate websites intelligently
    - Extract company values
    - Classify as soft/hard values
    - Generate detailed reports
    """)

def search_based_interface():
    """Interface for search-term based crawling"""
    st.header("🔍 Search-Based Crawling")
    
    st.markdown("""
    Enter a search term to find and analyze companies. The system will:
    1. Search for top companies matching your query
    2. Crawl their websites using AI navigation
    3. Extract and analyze their values
    4. Generate comprehensive reports
    """)
    
    # Crawl Goal (NEW: Makes crawling faster and more focused)
    goal = st.selectbox(
        "🎯 What are you looking for?",
        options=[
            "Company values and culture",
            "Pricing and plans",
            "Products and services",
            "Company information",
            "Team and leadership",
            "Custom goal"
        ],
        help="This helps AI focus on relevant pages and skip unnecessary content"
    )
    
    custom_goal = None
    if goal == "Custom goal":
        custom_goal = st.text_input(
            "Specify your goal",
            placeholder="e.g., sustainability initiatives, technology stack, partnerships"
        )
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        search_term = st.text_input(
            "Search Term",
            placeholder="e.g., Software development consultancy finland",
            help="Enter keywords to search for companies"
        )
    
    with col2:
        num_results = st.number_input(
            "Number of Results",
            min_value=1,
            max_value=20,
            value=5,
            help="How many top search results to analyze"
        )
    
    if st.button("🚀 Start Search-Based Crawl", type="primary", disabled=st.session_state.is_processing):
        if not search_term:
            st.error("Please enter a search term")
            return
        
        if goal == "Custom goal" and not custom_goal:
            st.error("Please specify your custom goal")
            return
        
        if not settings.openai_api_key:
            st.error("❌ API key not configured. Please check the sidebar for setup instructions.")
            return
        
        final_goal = custom_goal if goal == "Custom goal" else goal
        run_search_crawl(search_term, num_results, final_goal)

def csv_based_interface():
    """Interface for CSV list-based crawling"""
    st.header("📄 CSV-Based Crawling")
    
    st.markdown("""
    Upload a CSV file with company URLs. The CSV should have:
    - A column named `url`, `URL`, or `website`
    - Optional: `company` or `name` column for company names
    """)
    
    # Sample CSV download
    col1, col2 = st.columns([1, 3])
    with col1:
        if st.button("📥 Download Sample CSV"):
            csv_handler = CSVHandler()
            sample_path = Path("sample_urls.csv")
            csv_handler.create_sample_csv(sample_path)
            
            with open(sample_path, 'r') as f:
                st.download_button(
                    label="Download sample_urls.csv",
                    data=f.read(),
                    file_name="sample_urls.csv",
                    mime="text/csv"
                )
    
    # File upload
    uploaded_file = st.file_uploader(
        "Upload CSV File",
        type=['csv'],
        help="Upload a CSV file with company URLs"
    )
    
    if uploaded_file is not None:
        # Preview CSV
        try:
            df_preview = pd.read_csv(uploaded_file)
            st.markdown("**Preview:**")
            st.dataframe(df_preview.head(), use_container_width=True)
            
            # Reset file pointer
            uploaded_file.seek(0)
            
            if st.button("🚀 Start CSV-Based Crawl", type="primary", disabled=st.session_state.is_processing):
                if not settings.openai_api_key:
                    st.error("❌ API key not configured. Please check the sidebar for setup instructions.")
                    return
                
                run_csv_crawl(uploaded_file)
        
        except Exception as e:
            st.error(f"Error reading CSV: {e}")

def run_search_crawl(search_term: str, num_results: int, goal: str = "Company values and culture"):
    """Execute search-based crawl with specified goal"""
    st.session_state.is_processing = True
    
    with st.spinner(f"🤖 AI is crawling for: {goal}..."):
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        status_text.text("Searching for companies...")
        progress_bar.progress(20)
        
        try:
            orchestrator = CrawlOrchestrator()
            
            status_text.text(f"Crawling websites with AI (goal: {goal})...")
            progress_bar.progress(40)
            
            # Run async function with goal
            results = asyncio.run(
                orchestrator.run_search_based_crawl(search_term, num_results, goal)
            )
            
            progress_bar.progress(80)
            status_text.text("Generating reports...")
            
            progress_bar.progress(100)
            status_text.text("✅ Complete!")
            
            st.session_state.results = results
            st.session_state.is_processing = False
            
            display_results()
            
        except Exception as e:
            st.error(f"❌ Error during crawl: {e}")
            logger.error(f"Crawl error: {e}")
            st.session_state.is_processing = False

def run_csv_crawl(uploaded_file):
    """Execute CSV-based crawl"""
    st.session_state.is_processing = True
    
    # Save uploaded file temporarily
    temp_path = Path("temp_upload.csv")
    with open(temp_path, 'wb') as f:
        f.write(uploaded_file.getvalue())
    
    with st.spinner("🤖 AI is crawling and analyzing websites..."):
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        status_text.text("Reading CSV file...")
        progress_bar.progress(20)
        
        try:
            orchestrator = CrawlOrchestrator()
            
            status_text.text("Crawling websites with AI navigation...")
            progress_bar.progress(40)
            
            # Run async function
            results = asyncio.run(
                orchestrator.run_csv_based_crawl(temp_path)
            )
            
            progress_bar.progress(80)
            status_text.text("Generating reports...")
            
            progress_bar.progress(100)
            status_text.text("✅ Complete!")
            
            st.session_state.results = results
            st.session_state.is_processing = False
            
            # Clean up temp file
            temp_path.unlink()
            
            display_results()
            
        except Exception as e:
            st.error(f"❌ Error during crawl: {e}")
            logger.error(f"Crawl error: {e}")
            st.session_state.is_processing = False
            temp_path.unlink()

def display_results():
    """Display crawl results"""
    if not st.session_state.results:
        return
    
    results = st.session_state.results
    
    if not results.get("success"):
        st.error(f"Crawl failed: {results.get('error', 'Unknown error')}")
        return
    
    st.markdown("---")
    st.header("📊 Results")
    
    # Summary metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Companies Analyzed", results["num_companies"])
    with col2:
        if "search_term" in results:
            st.metric("Search Term", f'"{results["search_term"]}"')
    with col3:
        st.metric("Reports Generated", len(results["analyses"]) + 1)
    
    # Results table
    st.subheader("📈 Company Values Analysis")
    
    if "reports" in results and "aggregate_dataframe" in results["reports"]:
        df = results["reports"]["aggregate_dataframe"]
        st.dataframe(df, use_container_width=True, height=400)
        
        # Download options
        st.markdown("### 📥 Download Reports")
        col1, col2 = st.columns(2)
        
        with col1:
            # CSV download
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download as CSV",
                data=csv,
                file_name="company_values_analysis.csv",
                mime="text/csv"
            )
        
        with col2:
            # Excel download
            excel_path = results["reports"]["aggregate_excel"]
            if excel_path.exists():
                with open(excel_path, 'rb') as f:
                    st.download_button(
                        label="Download as Excel",
                        data=f.read(),
                        file_name="company_values_analysis.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
        
        # Individual company details
        st.markdown("---")
        st.subheader("🏢 Individual Company Details")
        
        for analysis in results["analyses"]:
            with st.expander(f"{analysis.company_name} - {analysis.website}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**Soft Values (Culture)**")
                    if analysis.soft_values:
                        for val in analysis.soft_values:
                            st.markdown(f"- {val}")
                    else:
                        st.write("*None identified*")
                
                with col2:
                    st.markdown("**Hard Values (Business)**")
                    if analysis.hard_values:
                        for val in analysis.hard_values:
                            st.markdown(f"- {val}")
                    else:
                        st.write("*None identified*")
                
                st.markdown("**Summary**")
                st.info(analysis.summary)
                
                st.markdown(f"**Confidence Score:** {analysis.confidence_score:.0%}")

def main():
    """Main application"""
    init_session_state()
    display_header()
    display_sidebar()
    
    # Main content tabs
    tab1, tab2 = st.tabs(["🔍 Search-Based", "📄 CSV-Based"])
    
    with tab1:
        search_based_interface()
    
    with tab2:
        csv_based_interface()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <small>AI-Assisted Web Crawling Platform | Bootcamp Prototype | Powered by LiteLLM</small>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
