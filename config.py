"""
Configuration management for AI-Assisted Web Crawling Platform
Uses LiteLLM for unified LLM access across multiple providers
"""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # LiteLLM Configuration
    # LiteLLM automatically detects API keys from environment:
    # OPENAI_API_KEY, AZURE_API_KEY, ANTHROPIC_API_KEY, etc.
    openai_api_key: Optional[str] = None
    azure_api_key: Optional[str] = None
    azure_api_base: Optional[str] = None
    azure_api_version: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    
    # Model selection (LiteLLM format)
    llm_model: str = "gpt-4-turbo-preview"
    
    # Crawler settings (OPTIMIZED for speed)
    max_crawl_depth: int = 3  # Reduced pages per site
    default_search_results: int = 5
    crawl_timeout: int = 15  # Faster timeout (was 30s)
    user_agent: str = "Mozilla/5.0 (compatible; AI-Crawler-Bootcamp/1.0)"
    parallel_crawl_batch: int = 3  # Crawl 3 sites simultaneously
    
    # Output settings
    output_dir: Path = Path("./outputs")
    reports_dir: Path = Path("./reports")
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create output directories
        self.output_dir.mkdir(exist_ok=True)
        self.reports_dir.mkdir(exist_ok=True)
    
    def get_litellm_params(self) -> dict:
        """Get parameters for LiteLLM completion calls"""
        params = {
            "model": self.llm_model,
            "temperature": 0.7,
            "max_tokens": 2000,
        }
        
        # Add provider-specific settings if needed
        if self.azure_api_base:
            params["api_base"] = self.azure_api_base
        if self.azure_api_version:
            params["api_version"] = self.azure_api_version
            
        return params


# Global settings instance
settings = Settings()
