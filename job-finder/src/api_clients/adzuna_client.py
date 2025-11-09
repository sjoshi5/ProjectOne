"""
Adzuna API Client for job searching.
API Documentation: https://developer.adzuna.com/docs/search
"""

import os
import logging
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from .base_client import BaseAPIClient

logger = logging.getLogger(__name__)


class AdzunaClient(BaseAPIClient):
    """
    Client for Adzuna Job Search API.
    Free tier: 250 calls/month
    """

    BASE_URL = "https://api.adzuna.com/v1/api/jobs"

    def __init__(self, app_id: Optional[str] = None, api_key: Optional[str] = None,
                 country: str = "us", rate_limit_delay: float = 1.0):
        """
        Initialize Adzuna API client.

        Args:
            app_id: Adzuna App ID (from environment if not provided)
            api_key: Adzuna API Key (from environment if not provided)
            country: Country code (default: us)
            rate_limit_delay: Delay between requests in seconds
        """
        super().__init__(rate_limit_delay)

        self.app_id = app_id or os.getenv('ADZUNA_APP_ID')
        self.api_key = api_key or os.getenv('ADZUNA_API_KEY')
        self.country = country

        if not self.app_id or not self.api_key:
            logger.warning("Adzuna API credentials not found. This client will not work.")

    def get_source_name(self) -> str:
        """Return the name of this job source."""
        return "Adzuna"

    def search_jobs(self,
                   job_title: str,
                   location: str,
                   max_days_old: int = 2,
                   results_per_page: int = 50,
                   **kwargs) -> List[Dict]:
        """
        Search for jobs on Adzuna.

        Args:
            job_title: Job title to search for
            location: Location to search in
            max_days_old: Maximum age of postings in days
            results_per_page: Number of results per page (max 50)
            **kwargs: Additional parameters

        Returns:
            List of standardized job dictionaries
        """
        if not self.app_id or not self.api_key:
            logger.error("Cannot search Adzuna: Missing credentials")
            return []

        jobs = []
        page = 1
        max_pages = 3  # Limit to prevent excessive API usage

        logger.info(f"Searching Adzuna for '{job_title}' in '{location}'")

        while page <= max_pages:
            url = f"{self.BASE_URL}/{self.country}/search/{page}"

            params = {
                'app_id': self.app_id,
                'app_key': self.api_key,
                'what': job_title,
                'where': location,
                'results_per_page': min(results_per_page, 50),
                'max_days_old': max_days_old,
                'sort_by': 'date'
            }

            response = self._make_request(url, params=params)

            if not response:
                logger.warning(f"No response from Adzuna on page {page}")
                break

            results = response.get('results', [])
            if not results:
                logger.info(f"No more results from Adzuna on page {page}")
                break

            for job in results:
                try:
                    standardized_job = self._standardize_adzuna_job(job)
                    jobs.append(standardized_job)
                except Exception as e:
                    logger.error(f"Error standardizing Adzuna job: {e}")
                    continue

            # Check if there are more pages
            total_results = response.get('count', 0)
            if len(jobs) >= total_results:
                break

            page += 1

        logger.info(f"Found {len(jobs)} jobs from Adzuna")
        return jobs

    def _standardize_adzuna_job(self, raw_job: Dict) -> Dict:
        """
        Convert Adzuna job format to standardized format.

        Args:
            raw_job: Raw job data from Adzuna API

        Returns:
            Standardized job dictionary
        """
        # Parse posted date
        created_date = raw_job.get('created')
        posted_date = self._parse_date(created_date) if created_date else None

        # Extract salary information
        salary_min = raw_job.get('salary_min')
        salary_max = raw_job.get('salary_max')

        # Build company career page URL if available
        company_name = raw_job.get('company', {}).get('display_name', 'N/A')

        return {
            'title': raw_job.get('title', 'N/A'),
            'company': company_name,
            'location': raw_job.get('location', {}).get('display_name', 'N/A'),
            'description': raw_job.get('description', ''),
            'url': raw_job.get('redirect_url', ''),
            'posted_date': posted_date,
            'days_old': self._calculate_days_old(posted_date) if posted_date else None,
            'salary_min': salary_min,
            'salary_max': salary_max,
            'salary_currency': 'USD' if self.country == 'us' else None,
            'contract_type': raw_job.get('contract_type'),
            'category': raw_job.get('category', {}).get('label'),
            'source': self.get_source_name(),
            'raw_data': raw_job
        }

    def get_job_details(self, job_id: str) -> Optional[Dict]:
        """
        Get detailed information about a specific job.

        Args:
            job_id: Adzuna job ID

        Returns:
            Detailed job information or None
        """
        if not self.app_id or not self.api_key:
            logger.error("Cannot get job details: Missing credentials")
            return None

        url = f"{self.BASE_URL}/{self.country}/details/{job_id}"

        params = {
            'app_id': self.app_id,
            'app_key': self.api_key
        }

        response = self._make_request(url, params=params)
        return response
