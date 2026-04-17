"""
Job scraping API endpoint
Extracts job descriptions from URLs
"""

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, HttpUrl
import httpx
import re
from bs4 import BeautifulSoup
from typing import Optional
from errors import ScraperException, ScraperBlockedException, ScraperInvalidURLException

router = APIRouter()


class ScrapeRequest(BaseModel):
    url: HttpUrl


class ScrapeResponse(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    description: str
    source: str
    url: str


def extract_job_info(html: str, url: str) -> ScrapeResponse:
    """Extract job information from HTML content"""
    soup = BeautifulSoup(html, 'html.parser')

    # Extract title
    title = None
    title_selectors = [
        'h1[data-testid="job-title"]',
        'h1.job-title',
        '.job-title',
        'h1',
        '[class*="title"]'
    ]

    for selector in title_selectors:
        element = soup.select_one(selector)
        if element:
            title = element.get_text(strip=True)
            break

    # Extract company
    company = None
    company_selectors = [
        '[data-testid="company-name"]',
        '.company-name',
        '.employer',
        '[class*="company"]'
    ]

    for selector in company_selectors:
        element = soup.select_one(selector)
        if element:
            company = element.get_text(strip=True)
            break

    # Extract description
    description = ""
    desc_selectors = [
        '[data-testid="job-description"]',
        '.job-description',
        '.description',
        '#job-description',
        '[class*="description"]',
        'article',
        'main'
    ]

    for selector in desc_selectors:
        element = soup.select_one(selector)
        if element:
            description = element.get_text(strip=True)
            if len(description) > 100:  # Minimum length check
                break

    # Clean up description
    description = re.sub(r'\s+', ' ', description).strip()

    # Determine source
    if 'linkedin.com' in url:
        source = 'LinkedIn'
    elif 'indeed.com' in url:
        source = 'Indeed'
    elif 'glassdoor.com' in url:
        source = 'Glassdoor'
    elif 'greenhouse.io' in url:
        source = 'Greenhouse'
    elif 'ashbyhq.com' in url:
        source = 'Ashby'
    else:
        source = 'Web'

    return ScrapeResponse(
        title=title,
        company=company,
        description=description,
        source=source,
        url=url
    )


@router.post(
    "/scrape-job",
    response_model=ScrapeResponse,
    status_code=status.HTTP_200_OK,
    summary="Scrape Job Description",
    description="Extract job description from a job posting URL",
    responses={
        200: {"model": ScrapeResponse, "description": "Successfully scraped job description"},
        400: {"model": dict, "description": "Invalid URL"},
        500: {"model": dict, "description": "Scraping failed"},
    },
)
async def scrape_job(request: ScrapeRequest):
    """
    Scrape job description from a URL

    This endpoint:
    1. Fetches the HTML content from the provided URL
    2. Parses the HTML to extract job title, company, and description
    3. Returns structured job information

    **Supported Sites:**
    - LinkedIn Jobs
    - Indeed
    - Glassdoor
    - Greenhouse
    - Ashby
    - Generic web pages

    **Request Body:**
    - url: Job posting URL (required)

    **Response:**
    - title: Job title (if found)
    - company: Company name (if found)
    - description: Job description text
    - source: Platform where job was posted
    - url: Original URL
    """
    try:
        url = str(request.url)

        # Use a proxy service to avoid CORS issues
        proxy_url = f"https://api.allorigins.win/get?url={url}"

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(proxy_url)

            if response.status_code != 200:
                raise ScraperException(
                    message="Failed to fetch job posting from the source.",
                    status_code=response.status_code
                )

            data = response.json()
            html_content = data.get('contents', '')

            if not html_content:
                raise ScraperBlockedException(
                    message="No content received from the job posting URL. The site might be blocking automated access."
                )

            # Extract job information
            job_info = extract_job_info(html_content, url)

            if not job_info.description:
                raise ScraperException(
                    message="Could not extract job description from the page. The structure might be unsupported."
                )

            return job_info

    except httpx.TimeoutException:
        raise ScraperException(
            message="Request timed out while fetching job posting.",
            status_code=status.HTTP_408_REQUEST_TIMEOUT,
            retryable=True
        )
    except (ScraperException, ScraperBlockedException, ScraperInvalidURLException):
        raise
    except Exception as e:
        raise ScraperException(message=f"Scraping failed: {str(e)}")