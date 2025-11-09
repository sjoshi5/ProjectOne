"""
Job Deduplicator - Removes duplicate job postings from multiple sources.
Uses various techniques to identify similar jobs.
"""

import re
import logging
from typing import List, Dict, Set
from difflib import SequenceMatcher

logger = logging.getLogger(__name__)


class JobDeduplicator:
    """
    Identifies and removes duplicate job postings.
    Handles jobs that appear on multiple job boards.
    """

    def __init__(self, similarity_threshold: float = 0.85):
        """
        Initialize the deduplicator.

        Args:
            similarity_threshold: Threshold for considering jobs as duplicates (0-1)
        """
        self.similarity_threshold = similarity_threshold

    def deduplicate(self, jobs: List[Dict]) -> List[Dict]:
        """
        Remove duplicate jobs from the list.

        Args:
            jobs: List of job dictionaries

        Returns:
            Deduplicated list of jobs
        """
        if not jobs:
            return []

        unique_jobs = []
        seen_signatures = set()

        for job in jobs:
            # Create job signature
            signature = self._create_job_signature(job)

            # Check if we've seen this exact signature
            if signature in seen_signatures:
                logger.debug(f"Exact duplicate found: {job.get('title')} at {job.get('company')}")
                continue

            # Check for similar jobs
            if self._is_similar_to_existing(job, unique_jobs):
                logger.debug(f"Similar duplicate found: {job.get('title')} at {job.get('company')}")
                continue

            # Job is unique
            unique_jobs.append(job)
            seen_signatures.add(signature)

        logger.info(f"Deduplicated {len(jobs)} jobs to {len(unique_jobs)} unique jobs")
        return unique_jobs

    def _create_job_signature(self, job: Dict) -> str:
        """
        Create a unique signature for a job.

        Args:
            job: Job dictionary

        Returns:
            Signature string
        """
        # Normalize strings
        title = self._normalize_string(job.get('title', ''))
        company = self._normalize_string(job.get('company', ''))
        location = self._normalize_string(job.get('location', ''))

        return f"{title}|{company}|{location}"

    def _normalize_string(self, s: str) -> str:
        """
        Normalize string for comparison.

        Args:
            s: String to normalize

        Returns:
            Normalized string
        """
        if not s:
            return ''

        # Convert to lowercase
        s = s.lower()

        # Remove extra whitespace
        s = ' '.join(s.split())

        # Remove common variations
        s = re.sub(r'\s*-\s*', '-', s)
        s = re.sub(r'[^\w\s-]', '', s)

        return s.strip()

    def _is_similar_to_existing(self, job: Dict, existing_jobs: List[Dict]) -> bool:
        """
        Check if job is similar to any existing job.

        Args:
            job: Job to check
            existing_jobs: List of existing unique jobs

        Returns:
            True if similar job found
        """
        job_title = self._normalize_string(job.get('title', ''))
        job_company = self._normalize_string(job.get('company', ''))
        job_location = self._normalize_string(job.get('location', ''))

        for existing in existing_jobs:
            existing_title = self._normalize_string(existing.get('title', ''))
            existing_company = self._normalize_string(existing.get('company', ''))
            existing_location = self._normalize_string(existing.get('location', ''))

            # Same company and similar title/location
            if job_company == existing_company and job_company:
                title_similarity = self._string_similarity(job_title, existing_title)
                location_similarity = self._string_similarity(job_location, existing_location)

                # If title is very similar and location matches or is similar
                if title_similarity >= self.similarity_threshold:
                    if location_similarity >= 0.7 or job_location == existing_location:
                        return True

            # Similar title and location, but company might differ slightly
            # (e.g., "Google" vs "Google LLC")
            title_similarity = self._string_similarity(job_title, existing_title)
            company_similarity = self._string_similarity(job_company, existing_company)
            location_similarity = self._string_similarity(job_location, existing_location)

            if (title_similarity >= self.similarity_threshold and
                company_similarity >= self.similarity_threshold and
                location_similarity >= 0.7):
                return True

        return False

    def _string_similarity(self, s1: str, s2: str) -> float:
        """
        Calculate similarity between two strings.

        Args:
            s1: First string
            s2: Second string

        Returns:
            Similarity ratio (0-1)
        """
        if not s1 or not s2:
            return 0.0

        return SequenceMatcher(None, s1, s2).ratio()

    def merge_duplicate_info(self, jobs: List[Dict]) -> List[Dict]:
        """
        Instead of removing duplicates, merge information from them.
        Keeps the job with highest legitimacy score and adds sources.

        Args:
            jobs: List of job dictionaries

        Returns:
            List of jobs with merged information
        """
        if not jobs:
            return []

        job_groups = {}  # signature -> list of jobs

        # Group similar jobs
        for job in jobs:
            signature = self._create_job_signature(job)

            if signature not in job_groups:
                job_groups[signature] = []

            job_groups[signature].append(job)

        merged_jobs = []

        for signature, group in job_groups.items():
            if len(group) == 1:
                merged_jobs.append(group[0])
            else:
                # Merge duplicate jobs
                merged = self._merge_job_group(group)
                merged_jobs.append(merged)

        logger.info(f"Merged {len(jobs)} jobs into {len(merged_jobs)} unique postings")
        return merged_jobs

    def _merge_job_group(self, jobs: List[Dict]) -> Dict:
        """
        Merge a group of duplicate jobs into one.

        Args:
            jobs: List of duplicate jobs

        Returns:
            Merged job dictionary
        """
        # Sort by legitimacy score (highest first)
        sorted_jobs = sorted(
            jobs,
            key=lambda x: x.get('legitimacy_score', 0),
            reverse=True
        )

        # Start with the highest scoring job
        merged = sorted_jobs[0].copy()

        # Collect all sources
        sources = [job.get('source') for job in jobs if job.get('source')]
        merged['sources'] = list(set(sources))
        merged['found_on_multiple_sites'] = len(sources) > 1

        # If one has a direct URL and others don't, prefer that
        for job in sorted_jobs:
            if job.get('company_website'):
                merged['company_website'] = job['company_website']
                break

        # Use the longest description
        descriptions = [job.get('description', '') for job in jobs]
        merged['description'] = max(descriptions, key=len) if descriptions else ''

        return merged
