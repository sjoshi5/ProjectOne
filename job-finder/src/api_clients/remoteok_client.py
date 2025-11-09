"""
RemoteOK API Client for remote job searching.
Public API - no authentication required.
API Documentation: https://remoteok.com/api
"""

import logging
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from .base_client import BaseAPIClient

logger = logging.getLogger(__name__)


class RemoteOKClient(BaseAPIClient):
    """
    Client for RemoteOK API.
    Free public API for remote job listings.
    """

    BASE_URL = "https://remoteok.com/api"

    def __init__(self, rate_limit_delay: float = 2.0):
        """
        Initialize RemoteOK API client.

        Args:
            rate_limit_delay: Delay between requests (RemoteOK requests slower rate)
        """
        super().__init__(rate_limit_delay)

    def get_source_name(self) -> str:
        """Return the name of this job source."""
        return "RemoteOK"

    def search_jobs(self,
                   job_title: str,
                   location: str,
                   max_days_old: int = 2,
                   **kwargs) -> List[Dict]:
        """
        Search for remote jobs on RemoteOK.

        Note: RemoteOK API returns all jobs, so we filter client-side.

        Args:
            job_title: Job title to search for
            location: Location (ignored for RemoteOK - all jobs are remote)
            max_days_old: Maximum age of postings in days
            **kwargs: Additional parameters

        Returns:
            List of standardized job dictionaries
        """
        jobs = []

        logger.info(f"Searching RemoteOK for '{job_title}'")

        # RemoteOK returns all jobs in one call
        response = self._make_request(self.BASE_URL)

        if not response:
            logger.warning("No response from RemoteOK")
            return []

        # First item is metadata, skip it
        job_listings = response[1:] if len(response) > 1 else []

        # Filter jobs based on criteria
        current_time = datetime.now()
        max_age = timedelta(days=max_days_old)

        for job in job_listings:
            try:
                # Filter by job title
                job_position = job.get('position', '').lower()
                if job_title.lower() not in job_position:
                    # Check if any word from job_title is in position
                    title_words = job_title.lower().split()
                    if not any(word in job_position for word in title_words if len(word) > 3):
                        continue

                # Filter by date
                epoch_time = job.get('epoch')
                if epoch_time:
                    posted_date = datetime.fromtimestamp(epoch_time)
                    age = current_time - posted_date

                    if age > max_age:
                        continue
                else:
                    # Skip jobs without date
                    continue

                standardized_job = self._standardize_remoteok_job(job)
                jobs.append(standardized_job)

            except Exception as e:
                logger.error(f"Error processing RemoteOK job: {e}")
                continue

        logger.info(f"Found {len(jobs)} jobs from RemoteOK")
        return jobs

    def _standardize_remoteok_job(self, raw_job: Dict) -> Dict:
        """
        Convert RemoteOK job format to standardized format.

        Args:
            raw_job: Raw job data from RemoteOK API

        Returns:
            Standardized job dictionary
        """
        # Parse posted date from epoch timestamp
        epoch_time = raw_job.get('epoch')
        posted_date = datetime.fromtimestamp(epoch_time) if epoch_time else None

        # Extract salary information (if available)
        salary_min = raw_job.get('salary_min')
        salary_max = raw_job.get('salary_max')

        # Build job URL
        slug = raw_job.get('slug', '')
        job_url = f"https://remoteok.com/remote-jobs/{slug}" if slug else raw_job.get('url', '')

        # Get company information
        company = raw_job.get('company', 'N/A')
        company_logo = raw_job.get('company_logo')

        # Tags/skills
        tags = raw_job.get('tags', [])

        return {
            'title': raw_job.get('position', 'N/A'),
            'company': company,
            'location': 'Remote',
            'description': raw_job.get('description', ''),
            'url': job_url,
            'posted_date': posted_date,
            'days_old': self._calculate_days_old(posted_date) if posted_date else None,
            'salary_min': salary_min,
            'salary_max': salary_max,
            'salary_currency': 'USD',
            'is_remote': True,
            'company_logo': company_logo,
            'tags': tags,
            'source': self.get_source_name(),
            'raw_data': raw_job
        }

    def get_all_tags(self) -> List[str]:
        """
        Get all available job tags/categories from RemoteOK.

        Returns:
            List of tag strings
        """
        response = self._make_request(self.BASE_URL)

        if not response or len(response) < 1:
            return []

        tags = set()
        job_listings = response[1:]

        for job in job_listings:
            job_tags = job.get('tags', [])
            tags.update(job_tags)

        return sorted(list(tags))
