"""
Base API Client class for job search APIs.
All specific API clients should inherit from this class.
"""

import requests
import logging
import time
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from ratelimit import limits, sleep_and_retry

logger = logging.getLogger(__name__)


class BaseAPIClient(ABC):
    """
    Abstract base class for job search API clients.
    Provides common functionality for all API clients.
    """

    def __init__(self, rate_limit_delay: float = 1.0):
        """
        Initialize the base API client.

        Args:
            rate_limit_delay: Delay between API calls in seconds
        """
        self.rate_limit_delay = rate_limit_delay
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'JobFinderBot/1.0 (Educational/Personal Use)'
        })

    @abstractmethod
    def search_jobs(self,
                   job_title: str,
                   location: str,
                   max_days_old: int = 2,
                   **kwargs) -> List[Dict]:
        """
        Search for jobs using the API.
        Must be implemented by subclasses.

        Args:
            job_title: The job title to search for
            location: The location to search in
            max_days_old: Maximum age of job postings in days
            **kwargs: Additional search parameters

        Returns:
            List of job dictionaries with standardized fields
        """
        pass

    @abstractmethod
    def get_source_name(self) -> str:
        """Return the name of this job source."""
        pass

    def _make_request(self, url: str, params: Optional[Dict] = None,
                     headers: Optional[Dict] = None, max_retries: int = 3) -> Optional[Dict]:
        """
        Make an HTTP GET request with retry logic.

        Args:
            url: The URL to request
            params: Query parameters
            headers: Additional headers
            max_retries: Maximum number of retry attempts

        Returns:
            JSON response as dictionary, or None if request failed
        """
        if headers:
            request_headers = {**self.session.headers, **headers}
        else:
            request_headers = self.session.headers

        for attempt in range(max_retries):
            try:
                # Rate limiting
                time.sleep(self.rate_limit_delay)

                response = self.session.get(
                    url,
                    params=params,
                    headers=request_headers,
                    timeout=30
                )

                response.raise_for_status()
                return response.json()

            except requests.exceptions.HTTPError as e:
                logger.error(f"HTTP error from {self.get_source_name()}: {e}")
                if response.status_code == 429:  # Rate limited
                    wait_time = 2 ** attempt  # Exponential backoff
                    logger.warning(f"Rate limited. Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                    continue
                elif response.status_code >= 500:  # Server error
                    if attempt < max_retries - 1:
                        time.sleep(2 ** attempt)
                        continue
                return None

            except requests.exceptions.RequestException as e:
                logger.error(f"Request error from {self.get_source_name()}: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                return None

        return None

    def _standardize_job(self, raw_job: Dict) -> Dict:
        """
        Convert API-specific job format to standardized format.
        Should be overridden by subclasses to handle their specific format.

        Args:
            raw_job: Raw job data from API

        Returns:
            Standardized job dictionary
        """
        return {
            'title': raw_job.get('title', 'N/A'),
            'company': raw_job.get('company', 'N/A'),
            'location': raw_job.get('location', 'N/A'),
            'description': raw_job.get('description', ''),
            'url': raw_job.get('url', ''),
            'posted_date': raw_job.get('posted_date'),
            'salary_min': raw_job.get('salary_min'),
            'salary_max': raw_job.get('salary_max'),
            'source': self.get_source_name(),
            'raw_data': raw_job
        }

    def _parse_date(self, date_string: str, date_format: Optional[str] = None) -> Optional[datetime]:
        """
        Parse date string to datetime object.

        Args:
            date_string: Date string to parse
            date_format: Optional format string for parsing

        Returns:
            datetime object or None if parsing failed
        """
        if not date_string:
            return None

        try:
            from dateutil import parser
            if date_format:
                return datetime.strptime(date_string, date_format)
            else:
                return parser.parse(date_string)
        except (ValueError, TypeError) as e:
            logger.warning(f"Failed to parse date '{date_string}': {e}")
            return None

    def _calculate_days_old(self, posted_date: datetime) -> Optional[int]:
        """
        Calculate how many days old a posting is.

        Args:
            posted_date: When the job was posted

        Returns:
            Number of days old, or None if calculation failed
        """
        if not posted_date:
            return None

        try:
            delta = datetime.now() - posted_date
            return delta.days
        except Exception as e:
            logger.warning(f"Failed to calculate days old: {e}")
            return None

    def close(self):
        """Close the session."""
        self.session.close()
