"""
Main orchestrator for the AI-assisted web crawling platform
Coordinates crawling, analysis, and report generation
"""
import asyncio
from typing import List, Dict, Any
from pathlib import Path
from loguru import logger
from crawler import crawl_single_site
from analyzer import ValuesAnalyzer, CompanyAnalysis
from report_generator import ReportGenerator
from input_handler import InputCoordinator


class CrawlOrchestrator:
    """
    Main orchestrator that coordinates the entire crawling and analysis pipeline
    """
    
    def __init__(self):
        self.input_coordinator = InputCoordinator()
        self.analyzer = ValuesAnalyzer()
        self.report_generator = ReportGenerator()
    
    async def run_search_based_crawl(self, search_term: str, num_results: int = 5, goal: str = "Company values and culture") -> Dict[str, Any]:
        """
        Run complete pipeline with search-term based input
        
        Args:
            search_term: Search query
            num_results: Number of top search results to crawl
            goal: What to look for (makes crawling faster and more focused)
            
        Returns:
            Dictionary with results and report paths
        """
        logger.info(f"Starting search-based crawl: '{search_term}' ({num_results} results) - Goal: {goal}")
        
        # Step 1: Get URLs from search
        url_data = await self.input_coordinator.get_urls_from_search(search_term, num_results)
        
        if not url_data:
            return {
                "success": False,
                "error": "No URLs found for search term",
                "analyses": [],
                "reports": {}
            }
        
        # Step 2: Crawl and analyze all sites with goal
        analyses = await self._crawl_and_analyze_sites(url_data, goal)
        
        # Step 3: Generate reports
        reports = self._generate_all_reports(analyses, search_term)
        
        return {
            "success": True,
            "search_term": search_term,
            "num_companies": len(analyses),
            "analyses": analyses,
            "reports": reports
        }
    
    async def run_csv_based_crawl(self, csv_path: Path) -> Dict[str, Any]:
        """
        Run complete pipeline with CSV list-based input
        
        Args:
            csv_path: Path to CSV file with URLs
            
        Returns:
            Dictionary with results and report paths
        """
        logger.info(f"Starting CSV-based crawl from {csv_path}")
        
        # Step 1: Get URLs from CSV
        url_data = await self.input_coordinator.get_urls_from_csv(csv_path)
        
        if not url_data:
            return {
                "success": False,
                "error": "No valid URLs found in CSV",
                "analyses": [],
                "reports": {}
            }
        
        # Step 2: Crawl and analyze all sites
        analyses = await self._crawl_and_analyze_sites(url_data)
        
        # Step 3: Generate reports
        reports = self._generate_all_reports(analyses, search_term=None)
        
        return {
            "success": True,
            "csv_source": str(csv_path),
            "num_companies": len(analyses),
            "analyses": analyses,
            "reports": reports
        }
    
    async def _crawl_and_analyze_sites(self, url_data: List[Dict[str, str]], goal: str = "Company values and culture") -> List[CompanyAnalysis]:
        """
        Crawl and analyze multiple sites (PARALLEL PROCESSING for speed)
        
        Args:
            url_data: List of dicts with 'url' and optional 'company' keys
            goal: What to look for (passed to AI for focused crawling)
            
        Returns:
            List of CompanyAnalysis objects
        """
        analyses = []
        
        # Process sites in parallel batches of 3 for faster crawling
        batch_size = 3
        for batch_start in range(0, len(url_data), batch_size):
            batch = url_data[batch_start:batch_start + batch_size]
            logger.info(f"Processing batch {batch_start//batch_size + 1}/{(len(url_data)-1)//batch_size + 1}")
            
            # Crawl all sites in batch simultaneously with goal
            crawl_tasks = [crawl_single_site(item['url'], goal=goal) for item in batch]
            crawl_results = await asyncio.gather(*crawl_tasks, return_exceptions=True)
            
            # Analyze all crawled sites simultaneously
            for idx, (item, crawl_data) in enumerate(zip(batch, crawl_results)):
                url = item['url']
                logger.info(f"Processing {batch_start + idx + 1}/{len(url_data)}: {url}")
                
                try:
                    if isinstance(crawl_data, Exception):
                        logger.warning(f"Crawl error for {url}: {crawl_data}")
                        continue
                    
                    if "error" in crawl_data:
                        logger.warning(f"Crawl error for {url}: {crawl_data['error']}")
                        continue
                    
                    # Analyze with AI
                    analysis = await self.analyzer.analyze_company(crawl_data)
                    
                    # Override company name if provided in CSV
                    if 'company' in item and item['company']:
                        analysis.company_name = item['company']
                    
                    analyses.append(analysis)
                    
                    # Generate individual site report
                    self.report_generator.generate_site_report(analysis, crawl_data)
                    
                except Exception as e:
                    logger.error(f"Error processing {url}: {e}")
                    continue
        
        return analyses
    
    def _generate_all_reports(self, analyses: List[CompanyAnalysis], 
                            search_term: str = None) -> Dict[str, Path]:
        """Generate all reports and return paths"""
        
        if not analyses:
            return {}
        
        # Generate aggregate report
        excel_path, df = self.report_generator.generate_aggregate_report(analyses, search_term)
        
        return {
            "aggregate_excel": excel_path,
            "aggregate_dataframe": df,
            "individual_reports_dir": self.report_generator.reports_dir
        }


async def run_example_use_case():
    """
    Run the example use case from the bootcamp requirements:
    Search: "Software development consultancy finland"
    Goal: Analyze how companies describe their values
    """
    logger.info("Running example use case...")
    
    orchestrator = CrawlOrchestrator()
    
    results = await orchestrator.run_search_based_crawl(
        search_term="Software development consultancy finland",
        num_results=5
    )
    
    if results["success"]:
        logger.info(f"✅ Example completed successfully!")
        logger.info(f"   Analyzed {results['num_companies']} companies")
        logger.info(f"   Reports: {results['reports']['aggregate_excel']}")
    else:
        logger.error(f"❌ Example failed: {results.get('error')}")
    
    return results


if __name__ == "__main__":
    # Run example when executed directly
    asyncio.run(run_example_use_case())
