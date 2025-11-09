"""
JSearch API Client via RapidAPI.
Aggregates jobs from Indeed, LinkedIn, Glassdoor, and other major job boards.
API Documentation: https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch
"""

import os
import logging
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from .base_client import BaseAPIClient

logger = logging.getLogger(__name__)


class JSearchClient(BaseAPIClient):
    """
    Client for JSearch API (via RapidAPI).
    Aggregates from multiple major job boards legally.
    """

    BASE_URL = "https://jsearch.p.rapidapi.com"

    def __init__(self, api_key: Optional[str] = None, rate_limit_delay: float = 1.5):
        """
        Initialize JSearch API client.

        Args:
            api_key: RapidAPI key (from environment if not provided)
            rate_limit_delay: Delay between requests in seconds
        """
        super().__init__(rate_limit_delay)

        self.api_key = api_key or os.getenv('RAPIDAPI_KEY')

        if not self.api_key:
            logger.warning("RapidAPI key not found. JSearch client will not work.")

    def get_source_name(self) -> str:
        """Return the name of this job source."""
        return "JSearch"

    def search_jobs(self,
                   job_title: str,
                   location: str,
                   max_days_old: int = 2,
                   num_pages: int = 3,
                   **kwargs) -> List[Dict]:
        """
        Search for jobs using JSearch API.

        Args:
            job_title: Job title to search for
            location: Location to search in
            max_days_old: Maximum age of postings in days
            num_pages: Number of pages to fetch (10 results per page)
            **kwargs: Additional parameters

        Returns:
            List of standardized job dictionaries
        """
        if not self.api_key:
            logger.error("Cannot search JSearch: Missing RapidAPI key")
            return []

        jobs = []
        page = 1

        logger.info(f"Searching JSearch for '{job_title}' in '{location}'")

        # Build search query
        query = f"{job_title} in {location}"

        # Calculate date_posted filter (today, 3day, week, month, all)
        if max_days_old <= 1:
            date_posted = "today"
        elif max_days_old <= 3:
            date_posted = "3days"
        else:
            date_posted = "week"

        while page <= num_pages:
            url = f"{self.BASE_URL}/search"

            params = {
                'query': query,
                'page': str(page),
                'num_pages': '1',
                'date_posted': date_posted,
                'remote_jobs_only': 'false'
            }

            # Add remote filter if location is "Remote"
            if location.lower() == 'remote':
                params['remote_jobs_only'] = 'true'

            headers = {
                'X-RapidAPI-Key': self.api_key,
                'X-RapidAPI-Host': 'jsearch.p.rapidapi.com'
            }

            response = self._make_request(url, params=params, headers=headers)

            if not response:
                logger.warning(f"No response from JSearch on page {page}")
                break

            results = response.get('data', [])
            if not results:
                logger.info(f"No more results from JSearch on page {page}")
                break

            for job in results:
                try:
                    standardized_job = self._standardize_jsearch_job(job)
                    jobs.append(standardized_job)
                except Exception as e:
                    logger.error(f"Error standardizing JSearch job: {e}")
                    continue

            page += 1

        logger.info(f"Found {len(jobs)} jobs from JSearch")
        return jobs

    def _standardize_jsearch_job(self, raw_job: Dict) -> Dict:
        """
        Convert JSearch job format to standardized format.

        Args:
            raw_job: Raw job data from JSearch API

        Returns:
            Standardized job dictionary
        """
        # Parse posted date
        posted_date_str = raw_job.get('job_posted_at_datetime_utc')
        posted_date = self._parse_date(posted_date_str) if posted_date_str else None

        # Extract salary information
        salary_min = raw_job.get('job_min_salary')
        salary_max = raw_job.get('job_max_salary')

        # Determine if remote
        is_remote = raw_job.get('job_is_remote', False)

        # Get employer info
        employer_name = raw_job.get('employer_name', 'N/A')
        employer_website = raw_job.get('employer_website')
        employer_logo = raw_job.get('employer_logo')

        return {
            'title': raw_job.get('job_title', 'N/A'),
            'company': employer_name,
            'location': raw_job.get('job_city') or raw_job.get('job_state') or raw_job.get('job_country', 'N/A'),
            'description': raw_job.get('job_description', ''),
            'url': raw_job.get('job_apply_link', ''),
            'posted_date': posted_date,
            'days_old': self._calculate_days_old(posted_date) if posted_date else None,
            'salary_min': salary_min,
            'salary_max': salary_max,
            'salary_currency': 'USD',
            'is_remote': is_remote,
            'employment_type': raw_job.get('job_employment_type'),
            'company_website': employer_website,
            'company_logo': employer_logo,
            'job_highlights': raw_job.get('job_highlights'),
            'job_required_experience': raw_job.get('job_required_experience'),
            'job_required_skills': raw_job.get('job_required_skills'),
            'source': self.get_source_name(),
            'original_source': raw_job.get('job_publisher', 'Unknown'),  # e.g., LinkedIn, Indeed
            'raw_data': raw_job
        }

    def get_job_details(self, job_id: str) -> Optional[Dict]:
        """
        Get detailed information about a specific job.

        Args:
            job_id: JSearch job ID

        Returns:
            Detailed job information or None
        """
        if not self.api_key:
            logger.error("Cannot get job details: Missing RapidAPI key")
            return None

        url = f"{self.BASE_URL}/job-details"

        params = {
            'job_id': job_id
        }

        headers = {
            'X-RapidAPI-Key': self.api_key,
            'X-RapidAPI-Host': 'jsearch.p.rapidapi.com'
        }

        response = self._make_request(url, params=params, headers=headers)
        return response
