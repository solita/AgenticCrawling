"""
AI agent for extracting and analyzing company values from crawled content
Uses LiteLLM for analysis and classification
"""
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import json
from loguru import logger
import litellm
from config import settings


@dataclass
class CompanyAnalysis:
    """Structured analysis of a company's values"""
    company_name: str
    website: str
    values_text: str
    soft_values: List[str]
    hard_values: List[str]
    summary: str
    confidence_score: float
    

class ValuesAnalyzer:
    """
    AI agent that analyzes company websites to extract and classify values
    Distinguishes between soft values (culture) and hard values (business)
    """
    
    def __init__(self):
        self.llm_params = settings.get_litellm_params()
    
    async def analyze_company(self, crawl_data: Dict[str, Any]) -> CompanyAnalysis:
        """
        Analyze crawled website data to extract company values
        
        Args:
            crawl_data: Data from web crawler containing website content
            
        Returns:
            CompanyAnalysis object with extracted values
        """
        url = crawl_data.get("url", "Unknown")
        logger.info(f"Analyzing company values for {url}")
        
        # Extract company name
        company_name = await self._extract_company_name(crawl_data)
        
        # Extract values text
        values_text = await self._extract_values_section(crawl_data)
        
        # Classify values
        soft_values, hard_values = await self._classify_values(values_text)
        
        # Generate summary
        summary = await self._generate_summary(company_name, values_text, soft_values, hard_values)
        
        return CompanyAnalysis(
            company_name=company_name,
            website=url,
            values_text=values_text,
            soft_values=soft_values,
            hard_values=hard_values,
            summary=summary,
            confidence_score=self._calculate_confidence(values_text, soft_values, hard_values)
        )
    
    async def _extract_company_name(self, crawl_data: Dict[str, Any]) -> str:
        """Extract company name from website content"""
        
        # Try to get from page title first
        pages = crawl_data.get("pages_crawled", [])
        if pages and pages[0].get("title"):
            title = pages[0]["title"]
            # Clean up common suffixes
            for suffix in [" - ", " | ", " – "]:
                if suffix in title:
                    return title.split(suffix)[0].strip()
            return title.strip()
        
        # Fallback to domain name
        url = crawl_data.get("url", "")
        from urllib.parse import urlparse
        domain = urlparse(url).netloc
        return domain.replace("www.", "").split(".")[0].title()
    
    async def _extract_values_section(self, crawl_data: Dict[str, Any]) -> str:
        """Extract the section discussing company values using AI"""
        
        content = crawl_data.get("main_content", "")
        if not content:
            return "No content available"
        
        # Limit content to avoid token limits
        content = content[:15000]
        
        try:
            prompt = f"""Extract the text where this company describes their values, mission, vision, or principles.
Look for sections about:
- Company values
- Mission and vision
- Core principles
- What we believe
- Our culture
- Guiding principles

Website content:
{content}

Extract ONLY the relevant text about values. If no clear values section exists, summarize what you can infer about their values from the content.
Keep it concise (max 500 words)."""

            response = litellm.completion(
                **self.llm_params,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.5,
                max_tokens=800
            )
            
            values_text = response.choices[0].message.content.strip()
            return values_text
            
        except Exception as e:
            logger.error(f"Error extracting values: {e}")
            # Fallback: search for keywords
            keywords = ["values", "mission", "vision", "principles", "culture", "believe"]
            sentences = content.split(".")
            relevant = [s for s in sentences if any(kw in s.lower() for kw in keywords)]
            return ". ".join(relevant[:10]) if relevant else "Could not extract values information"
    
    async def _classify_values(self, values_text: str) -> tuple[List[str], List[str]]:
        """
        Classify values as soft or hard using AI
        
        Soft values: People-oriented, cultural (e.g., caring, openness, collaboration)
        Hard values: Business-oriented, performance (e.g., efficiency, innovation, results)
        """
        
        if not values_text or values_text == "No content available":
            return [], []
        
        try:
            prompt = f"""Analyze these company values and classify them into two categories:

SOFT VALUES (people/culture-oriented):
- Examples: Caring, Openness, Transparency, Collaboration, Trust, Empathy, Respect, Integrity, Diversity, Inclusiveness, Work-life balance

HARD VALUES (business/performance-oriented):  
- Examples: Efficiency, Innovation, Excellence, Results, Accountability, Quality, Growth, Speed, Scalability, Profitability, Leadership, Competitiveness

Company values text:
{values_text}

Return your analysis as a JSON object:
{{
  "soft_values": ["value1", "value2", ...],
  "hard_values": ["value1", "value2", ...]
}}

List 3-7 values in each category. Be specific and use the exact terms from the text when possible."""

            response = litellm.completion(
                **self.llm_params,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=500
            )
            
            result = response.choices[0].message.content.strip()
            
            # Parse JSON response
            if "{" in result:
                start = result.index("{")
                end = result.rindex("}") + 1
                json_str = result[start:end]
                data = json.loads(json_str)
                
                soft_values = data.get("soft_values", [])
                hard_values = data.get("hard_values", [])
                
                return soft_values, hard_values
            
        except Exception as e:
            logger.error(f"Error classifying values: {e}")
        
        return [], []
    
    async def _generate_summary(self, company_name: str, values_text: str, 
                               soft_values: List[str], hard_values: List[str]) -> str:
        """Generate a brief summary of the company's value orientation"""
        
        if not soft_values and not hard_values:
            return "Unable to determine company values from available content"
        
        total = len(soft_values) + len(hard_values)
        if total == 0:
            return "No clear values identified"
        
        soft_ratio = len(soft_values) / total
        
        if soft_ratio > 0.6:
            orientation = "people and culture-focused"
        elif soft_ratio < 0.4:
            orientation = "performance and business-focused"
        else:
            orientation = "balanced between culture and performance"
        
        return f"{company_name} appears to be {orientation}, emphasizing {', '.join((soft_values + hard_values)[:3])}."
    
    def _calculate_confidence(self, values_text: str, soft_values: List[str], 
                            hard_values: List[str]) -> float:
        """Calculate confidence score for the analysis"""
        
        score = 0.0
        
        # Check if we have substantial content
        if len(values_text) > 100:
            score += 0.3
        if len(values_text) > 500:
            score += 0.2
        
        # Check if we found values
        if soft_values:
            score += 0.2
        if hard_values:
            score += 0.2
        
        # Check total number of values
        total_values = len(soft_values) + len(hard_values)
        if total_values >= 5:
            score += 0.1
        
        return min(score, 1.0)
