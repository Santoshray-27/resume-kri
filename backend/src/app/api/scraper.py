"""
Job scraping API endpoint
Extracts job descriptions from URLs with robustness
"""

import time
import random
from fastapi import APIRouter, HTTPException, status, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, HttpUrl
import httpx
import re
from bs4 import BeautifulSoup
from typing import Optional, List
from sqlalchemy.orm import Session
from database import get_db
from models import db_models
from utils.logger import logger
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
router = APIRouter()

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0"
]

class ScrapeRequest(BaseModel):
    url: HttpUrl

class ScrapeResponse(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    description: str
    source: str
    url: str

def extract_job_info(html: str, url: str) -> ScrapeResponse:
    soup = BeautifulSoup(html, 'html.parser')

    # Extract title
    title = None
    title_selectors = ['h1[data-testid="job-title"]', 'h1.job-title', '.job-title', 'h1', '[class*="title"]']
    for selector in title_selectors:
        element = soup.select_one(selector)
        if element:
            title = element.get_text(strip=True)
            break

    # Extract company
    company = None
    company_selectors = ['[data-testid="company-name"]', '.company-name', '.employer', '[class*="company"]']
    for selector in company_selectors:
        element = soup.select_one(selector)
        if element:
            company = element.get_text(strip=True)
            break

    # Extract description
    description = ""
    desc_selectors = ['[data-testid="job-description"]', '.job-description', '.description', '#job-description', '[class*="description"]', 'article', 'main']
    for selector in desc_selectors:
        element = soup.select_one(selector)
        if element:
            description = element.get_text(strip=True)
            if len(description) > 100:
                break

    description = re.sub(r'\s+', ' ', description).strip()
    source = 'Web'
    for s in ['LinkedIn', 'Indeed', 'Glassdoor', 'Greenhouse', 'Ashby']:
        if s.lower() in url.lower():
            source = s
            break

    return ScrapeResponse(title=title, company=company, description=description, source=source, url=url)

async def fetch_with_retry(url: str, max_retries: int = 3):
    async with httpx.AsyncClient(timeout=15.0) as client:
        for attempt in range(max_retries):
            try:
                headers = {"User-Agent": random.choice(USER_AGENTS)}
                # Try direct fetch first
                response = await client.get(url, headers=headers)
                if response.status_code == 200:
                    return response.text

                # If direct fails, try proxy
                proxy_url = f"https://api.allorigins.win/get?url={url}"
                response = await client.get(proxy_url)
                if response.status_code == 200:
                    return response.json().get('contents', '')

            except Exception as e:
                logger.warning(f"Scrape attempt {attempt+1} failed for {url}: {e}")
                if attempt == max_retries - 1:
                    raise e
                time.sleep(2 ** attempt) # Exponential backoff
    return None

@router.post("/scrape-job", response_model=ScrapeResponse)
@limiter.limit("10/minute")
async def scrape_job(request: Request, scrape_request: ScrapeRequest, db: Session = Depends(get_db)):
    url = str(scrape_request.url)

    # Check cache
    cached = db.query(db_models.ScraperCache).filter(db_models.ScraperCache.url == url).first()
    if cached:
        return extract_job_info(cached.content, url)

    try:
        html_content = await fetch_with_retry(url)
        if not html_content:
            raise HTTPException(status_code=500, detail="Failed to retrieve content")

        job_info = extract_job_info(html_content, url)
        if not job_info.description:
            raise HTTPException(status_code=500, detail="Could not extract description")

        # Cache results
        new_cache = db_models.ScraperCache(url=url, content=html_content)
        db.add(new_cache)
        db.commit()

        return job_info

    except Exception as e:
        logger.error(f"Scraping error for {url}: {e}")
        raise HTTPException(status_code=500, detail=f"Scraping failed: {str(e)}")
