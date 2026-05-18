"""
AI-powered web crawler that can navigate websites intelligently
Uses Playwright for browser automation and LiteLLM for AI decisions
"""
import asyncio
import json
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin, urlparse
from playwright.async_api import async_playwright, Page, Browser
from bs4 import BeautifulSoup
from loguru import logger
import litellm
from config import settings


class AIWebCrawler:
    """
    Intelligent web crawler that uses AI to navigate and extract information
    Unlike simple HTML fetchers, this actually navigates the site like a browser
    """
    
    def __init__(self):
        self.browser: Optional[Browser] = None
        self.visited_urls: set = set()
        
    async def __aenter__(self):
        """Async context manager entry"""
        playwright = await async_playwright().start()
        self.browser = await playwright.chromium.launch(headless=True)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.browser:
            await self.browser.close()
    
    async def crawl_website(self, url: str, max_pages: int = 5, goal: str = "Company values and culture") -> Dict[str, Any]:
        """
        Intelligently crawl a website using AI to navigate (OPTIMIZED for speed)
        
        Args:
            url: Starting URL to crawl
            max_pages: Maximum number of pages to visit (reduced to 5 for speed)
            goal: What to look for (helps AI focus on relevant pages)
            
        Returns:
            Dictionary containing extracted information
        """
        logger.info(f"Starting AI-powered crawl of {url} (Goal: {goal})")
        
        if not self.browser:
            raise RuntimeError("Browser not initialized. Use async context manager.")
        
        self.visited_urls = set()
        crawl_data = {
            "url": url,
            "pages_crawled": [],
            "main_content": "",
            "metadata": {}
        }
        
        try:
            # Create a new page
            page = await self.browser.new_page()
            await page.set_extra_http_headers({"User-Agent": settings.user_agent})
            
            # Store goal for AI navigation
            crawl_data["goal"] = goal
            
            # Start with the homepage
            await self._crawl_page(page, url, crawl_data, max_pages, goal)
            
            await page.close()
            
        except Exception as e:
            logger.error(f"Error crawling {url}: {e}")
            crawl_data["error"] = str(e)
        
        return crawl_data
    
    async def _crawl_page(self, page: Page, url: str, crawl_data: Dict, max_pages: int, goal: str = "Company values and culture"):
        """Recursively crawl pages using AI navigation with goal"""
        
        if len(self.visited_urls) >= max_pages or url in self.visited_urls:
            return
        
        self.visited_urls.add(url)
        logger.info(f"Crawling page {len(self.visited_urls)}/{max_pages}: {url}")
        
        try:
            # Navigate to the page (FASTER: domcontentloaded instead of networkidle)
            response = await page.goto(url, timeout=settings.crawl_timeout * 1000, wait_until="domcontentloaded")
            
            if not response or response.status != 200:
                logger.warning(f"Failed to load {url}: Status {response.status if response else 'None'}")
                return
            
            # Wait for content to load (REDUCED: 500ms instead of 2000ms)
            await page.wait_for_timeout(500)
            
            # Extract page content
            content = await page.content()
            soup = BeautifulSoup(content, 'lxml')
            
            # Remove scripts, styles, and navigation elements
            for tag in soup(['script', 'style', 'nav', 'header', 'footer']):
                tag.decompose()
            
            # Get text content
            text_content = soup.get_text(separator=' ', strip=True)
            text_content = ' '.join(text_content.split())  # Normalize whitespace
            
            # Store page data
            page_data = {
                "url": url,
                "title": await page.title(),
                "content": text_content[:5000],  # First 5000 chars
                "full_content": text_content
            }
            crawl_data["pages_crawled"].append(page_data)
            
            # Accumulate main content
            crawl_data["main_content"] += "\n\n" + text_content
            
            # Use AI to decide which links to follow (with goal)
            if len(self.visited_urls) < max_pages:
                important_links = await self._ai_select_links(page, url, soup, goal)
                
                # Follow important links
                for link in important_links[:min(3, max_pages - len(self.visited_urls))]:
                    if len(self.visited_urls) < max_pages:
                        await self._crawl_page(page, link, crawl_data, max_pages, goal)
        
        except Exception as e:
            logger.error(f"Error crawling page {url}: {e}")
    
    async def _ai_select_links(self, page: Page, current_url: str, soup: BeautifulSoup, goal: str = "Company values and culture") -> List[str]:
        """
        Use AI to intelligently select which links to follow based on goal
        This is what makes it "AI-powered navigation"
        """
        
        # Extract all links
        links = []
        base_domain = urlparse(current_url).netloc
        
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            full_url = urljoin(current_url, href)
            parsed = urlparse(full_url)
            
            # Only follow links on the same domain
            if parsed.netloc == base_domain and full_url not in self.visited_urls:
                link_text = a_tag.get_text(strip=True)
                links.append({
                    "url": full_url,
                    "text": link_text,
                    "context": str(a_tag.parent)[:200] if a_tag.parent else ""
                })
        
        if not links:
            return []
        
        # FAST FILTER: Pre-filter with goal-specific keywords (saves API calls)
        goal_keywords = {
            "Company values and culture": ['about', 'values', 'mission', 'culture', 'team', 'who-we-are'],
            "Pricing and plans": ['pricing', 'plans', 'cost', 'packages', 'subscription'],
            "Products and services": ['products', 'services', 'solutions', 'offerings'],
            "Company information": ['about', 'company', 'history', 'story', 'overview'],
            "Team and leadership": ['team', 'leadership', 'founders', 'people', 'management']
        }
        
        priority_keywords = goal_keywords.get(goal, ['about', 'values', 'mission'])
        skip_keywords = ['privacy', 'terms', 'cookie', 'login', 'contact', 'blog', 'news', 'careers']
        
        priority_links = []
        other_links = []
        
        for link in links:
            link_lower = (link['url'] + link['text']).lower()
            
            # Skip obvious irrelevant pages
            if any(skip in link_lower for skip in skip_keywords):
                continue
            
            # Prioritize goal-related pages
            if any(kw in link_lower for kw in priority_keywords):
                priority_links.append(link)
            else:
                other_links.append(link)
        
        # If we have clear priority links, use them directly (skip AI call for speed!)
        if len(priority_links) >= 3:
            logger.info(f"Found {len(priority_links)} relevant links for goal '{goal}' - skipping AI call")
            return [link['url'] for link in priority_links[:3]]
        
        # Otherwise, use AI on remaining links with goal
        candidate_links = (priority_links + other_links)[:15]
        
        # Use AI to rank links by importance (FASTER: goal-focused prompt)
        try:
            prompt = f"""Goal: Find pages about "{goal}"
Current URL: {current_url}
Available links: {json.dumps([l['url'] for l in candidate_links[:10]], indent=1)}

Pick TOP 3 most relevant to goal. Return JSON array: ["url1","url2","url3"]"""
            
            response = litellm.completion(
                model=settings.llm_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,  # Lower for faster, more deterministic
                max_tokens=100  # Reduced from 200
            )
            
            result = response.choices[0].message.content.strip()
            
            # Parse JSON response
            if result.startswith('['):
                selected_urls = json.loads(result)
                return selected_urls[:3]
            
        except Exception as e:
            logger.warning(f"AI link selection failed, using fallback: {e}")
        
        # Fallback: select links with keywords
        keywords = ['about', 'values', 'company', 'team', 'culture', 'mission', 'who-we-are']
        scored_links = []
        
        for link in links:
            score = sum(1 for kw in keywords if kw in link['url'].lower() or kw in link['text'].lower())
            scored_links.append((score, link['url']))
        
        scored_links.sort(reverse=True, key=lambda x: x[0])
        return [url for _, url in scored_links[:3]]


async def crawl_single_site(url: str, goal: str = "Company values and culture") -> Dict[str, Any]:
    """Helper function to crawl a single site with goal"""
    async with AIWebCrawler() as crawler:
        return await crawler.crawl_website(url, max_pages=5, goal=goal)
