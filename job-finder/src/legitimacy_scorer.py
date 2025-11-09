"""
Legitimacy Scorer - Evaluates job postings for authenticity and quality.
Scores jobs from 0-100 based on various signals.
"""

import re
import logging
from typing import Dict, List, Tuple
import validators

logger = logging.getLogger(__name__)


class LegitimacyScorer:
    """
    Scores job postings for legitimacy based on multiple factors.
    Higher scores indicate more legitimate/quality postings.
    """

    # Negative keywords that suggest low-quality postings
    SPAM_KEYWORDS = [
        'urgent', 'immediate', 'rockstar', 'ninja', 'guru', 'wizard',
        'unlimited earning potential', 'work from home', 'be your own boss',
        'no experience necessary', 'easy money', 'quick cash'
    ]

    # Positive keywords that suggest legitimate postings
    QUALITY_KEYWORDS = [
        'benefits', '401k', 'health insurance', 'pto', 'paid time off',
        'team', 'department', 'specific role', 'responsibilities'
    ]

    # Generic phrases that suggest template/fake postings
    GENERIC_PHRASES = [
        'fast-paced environment', 'dynamic team', 'wear many hats',
        'self-starter', 'detail-oriented', 'team player'
    ]

    # Suspicious experience range phrases
    VAGUE_EXPERIENCE = [
        '0-10 years', '1-15 years', '0-5 years experience',
        'any level', 'all levels welcome'
    ]

    def __init__(self, blocked_domains_file: str = None):
        """
        Initialize the legitimacy scorer.

        Args:
            blocked_domains_file: Path to file with blocked domains
        """
        self.blocked_domains = set()
        if blocked_domains_file:
            self._load_blocked_domains(blocked_domains_file)

    def _load_blocked_domains(self, filepath: str):
        """Load blocked domains from file."""
        try:
            with open(filepath, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        self.blocked_domains.add(line.lower())
            logger.info(f"Loaded {len(self.blocked_domains)} blocked domains")
        except FileNotFoundError:
            logger.warning(f"Blocked domains file not found: {filepath}")
        except Exception as e:
            logger.error(f"Error loading blocked domains: {e}")

    def score_job(self, job: Dict) -> Tuple[int, List[str]]:
        """
        Calculate legitimacy score for a job posting.

        Args:
            job: Job dictionary with standardized fields

        Returns:
            Tuple of (score, list of red flags)
        """
        score = 50  # Start at neutral
        red_flags = []

        # Check for immediate rejection criteria
        if self._should_reject(job):
            return 0, ["REJECTED: Failed critical legitimacy checks"]

        # HIGH VALUE SIGNALS (add points)

        # Direct company website application
        if self._has_direct_application(job):
            score += 20
        else:
            red_flags.append("No direct company application link")

        # Detailed job description
        desc_score, desc_flags = self._score_description(job.get('description', ''))
        score += desc_score
        red_flags.extend(desc_flags)

        # Salary range provided
        if job.get('salary_min') or job.get('salary_max'):
            score += 10

        # Specific company information
        if self._has_company_info(job):
            score += 10

        # Recent posting
        days_old = job.get('days_old')
        if days_old is not None:
            if days_old <= 1:
                score += 5
            elif days_old <= 2:
                score += 3

        # NEGATIVE SIGNALS (subtract points)

        # Generic/template description
        if self._is_generic_description(job.get('description', '')):
            score -= 20
            red_flags.append("Generic/template job description")

        # Spam keywords
        spam_count = self._count_spam_keywords(job.get('description', ''))
        if spam_count > 0:
            score -= min(spam_count * 5, 15)
            red_flags.append(f"Contains {spam_count} spam keywords")

        # Vague experience requirements
        if self._has_vague_experience(job.get('description', '')):
            score -= 15
            red_flags.append("Vague experience requirements")

        # Short description
        desc_length = len(job.get('description', ''))
        if desc_length < 200:
            score -= 10
            red_flags.append(f"Short description ({desc_length} chars)")

        # No valid URL
        if not self._has_valid_url(job.get('url', '')):
            score -= 20
            red_flags.append("Invalid or missing application URL")

        # Ensure score is within bounds
        score = max(0, min(100, score))

        return score, red_flags

    def _should_reject(self, job: Dict) -> bool:
        """
        Check if job should be immediately rejected.

        Args:
            job: Job dictionary

        Returns:
            True if job should be rejected
        """
        description = job.get('description', '').lower()
        url = job.get('url', '')

        # Check for payment requests
        if any(keyword in description for keyword in ['requires payment', 'pay to apply', 'application fee']):
            return True

        # Check for blocked domains
        if url:
            domain = self._extract_domain(url)
            if domain and domain.lower() in self.blocked_domains:
                return True

        # Check for minimum description length
        if len(description) < 50:
            return True

        # No company name
        if not job.get('company') or job.get('company') == 'N/A':
            return True

        return False

    def _has_direct_application(self, job: Dict) -> bool:
        """Check if job has direct company application link."""
        url = job.get('url', '')
        company_website = job.get('company_website', '')

        if not url:
            return False

        # Check if URL is from a known third-party job board
        third_party_domains = [
            'indeed.com', 'linkedin.com', 'glassdoor.com', 'monster.com',
            'ziprecruiter.com', 'careerbuilder.com'
        ]

        domain = self._extract_domain(url)
        if not domain:
            return False

        # If it's a third-party site, check if we have company website
        if any(tp in domain.lower() for tp in third_party_domains):
            return bool(company_website)

        # Otherwise, assume it's a direct application
        return True

    def _score_description(self, description: str) -> Tuple[int, List[str]]:
        """
        Score the job description quality.

        Args:
            description: Job description text

        Returns:
            Tuple of (score adjustment, red flags)
        """
        score = 0
        flags = []

        if not description:
            return -15, ["Missing job description"]

        desc_lower = description.lower()

        # Check length
        length = len(description)
        if length >= 500:
            score += 15
        elif length >= 300:
            score += 10
        elif length >= 200:
            score += 5

        # Check for specific technical requirements
        if re.search(r'\d+\+?\s*years?', desc_lower):
            score += 5

        # Check for quality keywords
        quality_count = sum(1 for kw in self.QUALITY_KEYWORDS if kw in desc_lower)
        score += min(quality_count * 3, 10)

        # Check for specific team/department mentions
        if any(word in desc_lower for word in ['team', 'department', 'group', 'division']):
            score += 5

        return score, flags

    def _is_generic_description(self, description: str) -> bool:
        """Check if description is overly generic."""
        if not description:
            return True

        desc_lower = description.lower()

        # Count generic phrases
        generic_count = sum(1 for phrase in self.GENERIC_PHRASES if phrase in desc_lower)

        # If more than 3 generic phrases, likely template
        return generic_count >= 3

    def _count_spam_keywords(self, description: str) -> int:
        """Count spam keywords in description."""
        if not description:
            return 0

        desc_lower = description.lower()
        return sum(1 for keyword in self.SPAM_KEYWORDS if keyword in desc_lower)

    def _has_vague_experience(self, description: str) -> bool:
        """Check for vague experience requirements."""
        if not description:
            return False

        desc_lower = description.lower()
        return any(phrase in desc_lower for phrase in self.VAGUE_EXPERIENCE)

    def _has_company_info(self, job: Dict) -> bool:
        """Check if job has specific company information."""
        company = job.get('company', '')
        company_website = job.get('company_website', '')

        return bool(company and company != 'N/A') and bool(company_website)

    def _has_valid_url(self, url: str) -> bool:
        """Check if URL is valid."""
        if not url:
            return False

        return validators.url(url) is True

    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL."""
        if not url:
            return ''

        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            return parsed.netloc
        except Exception:
            return ''

    def filter_jobs_by_score(self, jobs: List[Dict], min_score: int = 50) -> List[Dict]:
        """
        Filter jobs by minimum legitimacy score.

        Args:
            jobs: List of job dictionaries
            min_score: Minimum score threshold

        Returns:
            Filtered list of jobs
        """
        filtered = []

        for job in jobs:
            score, red_flags = self.score_job(job)
            job['legitimacy_score'] = score
            job['red_flags'] = red_flags

            if score >= min_score:
                filtered.append(job)
            else:
                logger.debug(f"Filtered out job '{job.get('title')}' with score {score}")

        logger.info(f"Filtered {len(filtered)}/{len(jobs)} jobs with score >= {min_score}")
        return filtered
