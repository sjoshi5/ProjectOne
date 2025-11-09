"""
Job Filters - Filter jobs based on various criteria.
Includes experience level, location, skills, and other requirements.
"""

import re
import logging
from typing import List, Dict, Optional, Set

logger = logging.getLogger(__name__)


class JobFilter:
    """
    Filters job postings based on various criteria.
    """

    def __init__(self, config: Dict):
        """
        Initialize job filter with configuration.

        Args:
            config: Configuration dictionary
        """
        self.config = config

    def filter_jobs(self, jobs: List[Dict]) -> List[Dict]:
        """
        Apply all filters to job list.

        Args:
            jobs: List of job dictionaries

        Returns:
            Filtered list of jobs
        """
        if not jobs:
            return []

        filtered = jobs

        # Apply location filter
        locations = self.config.get('locations', [])
        if locations:
            filtered = self._filter_by_location(filtered, locations)

        # Apply experience filter
        experience_keywords = self.config.get('experience_keywords', [])
        if experience_keywords:
            filtered = self._filter_by_experience(filtered, experience_keywords)

        # Apply education filter
        education_keywords = self.config.get('education_keywords', [])
        if education_keywords:
            filtered = self._filter_by_education(filtered, education_keywords)

        # Apply skills filter if specified
        required_skills = self.config.get('required_skills', [])
        if required_skills:
            filtered = self._filter_by_skills(filtered, required_skills)

        # Apply description length filter
        min_length = self.config.get('minimum_description_length', 0)
        if min_length > 0:
            filtered = self._filter_by_description_length(filtered, min_length)

        logger.info(f"Filtered {len(jobs)} jobs to {len(filtered)} matching criteria")
        return filtered

    def _filter_by_location(self, jobs: List[Dict], locations: List[str]) -> List[Dict]:
        """
        Filter jobs by location.

        Args:
            jobs: List of jobs
            locations: List of acceptable locations

        Returns:
            Filtered jobs
        """
        filtered = []

        # Normalize location strings
        normalized_locations = [loc.lower().strip() for loc in locations]

        for job in jobs:
            job_location = job.get('location', '').lower().strip()

            # Check if remote
            if 'remote' in normalized_locations and ('remote' in job_location or job.get('is_remote')):
                filtered.append(job)
                continue

            # Check if job location matches any acceptable location
            for location in normalized_locations:
                if location in job_location or job_location in location:
                    filtered.append(job)
                    break

        logger.debug(f"Location filter: {len(jobs)} -> {len(filtered)} jobs")
        return filtered

    def _filter_by_experience(self, jobs: List[Dict], experience_keywords: List[str]) -> List[Dict]:
        """
        Filter jobs by experience level.

        Args:
            jobs: List of jobs
            experience_keywords: Keywords to match (e.g., "3 years", "senior")

        Returns:
            Filtered jobs
        """
        filtered = []

        for job in jobs:
            title = job.get('title', '').lower()
            description = job.get('description', '').lower()
            combined = f"{title} {description}"

            # Check if any experience keyword matches
            for keyword in experience_keywords:
                if keyword.lower() in combined:
                    filtered.append(job)
                    # Add matched experience keyword to job
                    job['matched_experience'] = keyword
                    break

        logger.debug(f"Experience filter: {len(jobs)} -> {len(filtered)} jobs")
        return filtered

    def _filter_by_education(self, jobs: List[Dict], education_keywords: List[str]) -> List[Dict]:
        """
        Filter jobs by education requirements.

        Args:
            jobs: List of jobs
            education_keywords: Education-related keywords

        Returns:
            Filtered jobs (or jobs where education is mentioned)
        """
        filtered = []

        for job in jobs:
            description = job.get('description', '').lower()

            # Check if any education keyword matches OR if education is not mentioned
            # (some jobs don't specify education requirements)
            has_education_mention = any(keyword.lower() in description for keyword in education_keywords)

            # Also check if the word "degree" is in the description
            mentions_degree = 'degree' in description or 'education' in description

            # Include if:
            # 1. Matches our education keywords, OR
            # 2. Doesn't mention education at all (no hard requirement)
            if has_education_mention or not mentions_degree:
                filtered.append(job)
                if has_education_mention:
                    job['matched_education'] = True

        logger.debug(f"Education filter: {len(jobs)} -> {len(filtered)} jobs")
        return filtered

    def _filter_by_skills(self, jobs: List[Dict], required_skills: List[str]) -> List[Dict]:
        """
        Filter jobs by required skills.

        Args:
            jobs: List of jobs
            required_skills: List of required skill keywords

        Returns:
            Filtered jobs
        """
        filtered = []

        for job in jobs:
            title = job.get('title', '').lower()
            description = job.get('description', '').lower()
            combined = f"{title} {description}"

            # Count how many required skills are mentioned
            matched_skills = []
            for skill in required_skills:
                if skill.lower() in combined:
                    matched_skills.append(skill)

            # Require at least 50% of skills to match
            match_threshold = len(required_skills) * 0.5
            if len(matched_skills) >= match_threshold:
                filtered.append(job)
                job['matched_skills'] = matched_skills
                job['skills_match_percentage'] = int((len(matched_skills) / len(required_skills)) * 100)

        logger.debug(f"Skills filter: {len(jobs)} -> {len(filtered)} jobs")
        return filtered

    def _filter_by_description_length(self, jobs: List[Dict], min_length: int) -> List[Dict]:
        """
        Filter jobs by minimum description length.

        Args:
            jobs: List of jobs
            min_length: Minimum description length in characters

        Returns:
            Filtered jobs
        """
        filtered = [job for job in jobs if len(job.get('description', '')) >= min_length]

        logger.debug(f"Description length filter: {len(jobs)} -> {len(filtered)} jobs")
        return filtered

    def calculate_match_percentage(self, job: Dict) -> int:
        """
        Calculate overall match percentage for a job.

        Args:
            job: Job dictionary

        Returns:
            Match percentage (0-100)
        """
        score = 0
        total_criteria = 0

        # Location match
        locations = self.config.get('locations', [])
        if locations:
            total_criteria += 1
            job_location = job.get('location', '').lower()
            if any(loc.lower() in job_location for loc in locations):
                score += 1

        # Experience match
        if job.get('matched_experience'):
            total_criteria += 1
            score += 1
        elif self.config.get('experience_keywords'):
            total_criteria += 1

        # Education match
        if job.get('matched_education'):
            total_criteria += 1
            score += 1
        elif self.config.get('education_keywords'):
            total_criteria += 1

        # Skills match
        if job.get('matched_skills'):
            total_criteria += 1
            score += (len(job['matched_skills']) / len(self.config.get('required_skills', [1])))

        # Calculate percentage
        if total_criteria == 0:
            return 100  # No criteria specified, so it's a perfect match

        match_percentage = int((score / total_criteria) * 100)
        return match_percentage


def filter_by_date(jobs: List[Dict], max_days_old: int) -> List[Dict]:
    """
    Filter jobs by posting date.

    Args:
        jobs: List of jobs
        max_days_old: Maximum age in days

    Returns:
        Filtered jobs
    """
    filtered = []

    for job in jobs:
        days_old = job.get('days_old')

        # Include jobs with unknown date or within age limit
        if days_old is None or days_old <= max_days_old:
            filtered.append(job)

    logger.debug(f"Date filter (max {max_days_old} days): {len(jobs)} -> {len(filtered)} jobs")
    return filtered


def sort_jobs(jobs: List[Dict], sort_by: str = 'legitimacy_score') -> List[Dict]:
    """
    Sort jobs by specified criteria.

    Args:
        jobs: List of jobs
        sort_by: Field to sort by (default: legitimacy_score)

    Returns:
        Sorted jobs
    """
    reverse = True  # Default to descending

    if sort_by == 'posted_date':
        # Sort by date (newest first)
        sorted_jobs = sorted(
            jobs,
            key=lambda x: x.get('posted_date') or '',
            reverse=True
        )
    elif sort_by == 'days_old':
        # Sort by days old (newest first)
        sorted_jobs = sorted(
            jobs,
            key=lambda x: x.get('days_old') if x.get('days_old') is not None else 999,
            reverse=False
        )
    elif sort_by == 'legitimacy_score':
        # Sort by legitimacy score (highest first)
        sorted_jobs = sorted(
            jobs,
            key=lambda x: x.get('legitimacy_score', 0),
            reverse=True
        )
    elif sort_by == 'match_percentage':
        # Sort by match percentage (highest first)
        sorted_jobs = sorted(
            jobs,
            key=lambda x: x.get('match_percentage', 0),
            reverse=True
        )
    else:
        # Default: no sorting
        sorted_jobs = jobs

    return sorted_jobs
