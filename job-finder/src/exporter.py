"""
Job Exporter - Export jobs to various formats (CSV, JSON).
"""

import os
import csv
import json
import logging
from datetime import datetime
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class JobExporter:
    """
    Export jobs to various formats.
    """

    def __init__(self, output_dir: str = 'output'):
        """
        Initialize job exporter.

        Args:
            output_dir: Directory to save output files
        """
        self.output_dir = output_dir

        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)

    def export_to_csv(self, jobs: List[Dict], job_title: str = 'jobs',
                     filename: Optional[str] = None) -> str:
        """
        Export jobs to CSV file.

        Args:
            jobs: List of job dictionaries
            job_title: Job title for filename
            filename: Optional custom filename

        Returns:
            Path to created CSV file
        """
        if not jobs:
            logger.warning("No jobs to export")
            return ''

        # Generate filename
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            safe_title = job_title.replace(' ', '_').replace('/', '-')
            filename = f"jobs_{safe_title}_{timestamp}.csv"

        filepath = os.path.join(self.output_dir, filename)

        # Define CSV columns
        columns = [
            'Job Title',
            'Company Name',
            'Location',
            'Posting Date',
            'Days Since Posted',
            'Direct Application Link',
            'Company Website',
            'Legitimacy Score',
            'Salary Range',
            'Key Requirements Match (%)',
            'Red Flags',
            'Description Preview',
            'Source',
            'Employment Type',
            'Is Remote'
        ]

        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=columns)
                writer.writeheader()

                for job in jobs:
                    row = self._format_job_for_csv(job)
                    writer.writerow(row)

            logger.info(f"Exported {len(jobs)} jobs to {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Error exporting to CSV: {e}")
            return ''

    def _format_job_for_csv(self, job: Dict) -> Dict:
        """
        Format job dictionary for CSV export.

        Args:
            job: Job dictionary

        Returns:
            Formatted dictionary for CSV
        """
        # Format salary range
        salary_range = self._format_salary_range(job)

        # Format posting date
        posted_date = job.get('posted_date')
        if posted_date:
            if isinstance(posted_date, datetime):
                posted_date_str = posted_date.strftime('%Y-%m-%d')
            else:
                posted_date_str = str(posted_date)
        else:
            posted_date_str = 'N/A'

        # Format days old
        days_old = job.get('days_old')
        days_old_str = str(days_old) if days_old is not None else 'N/A'

        # Format red flags
        red_flags = job.get('red_flags', [])
        red_flags_str = '; '.join(red_flags) if red_flags else 'None'

        # Format description preview (first 200 chars)
        description = job.get('description', '')
        desc_preview = description[:200].replace('\n', ' ').replace('\r', ' ')
        if len(description) > 200:
            desc_preview += '...'

        # Format match percentage
        match_pct = job.get('match_percentage', job.get('skills_match_percentage', 'N/A'))

        # Format sources (if found on multiple sites)
        sources = job.get('sources', [job.get('source', 'N/A')])
        source_str = ', '.join(sources) if isinstance(sources, list) else str(sources)

        return {
            'Job Title': job.get('title', 'N/A'),
            'Company Name': job.get('company', 'N/A'),
            'Location': job.get('location', 'N/A'),
            'Posting Date': posted_date_str,
            'Days Since Posted': days_old_str,
            'Direct Application Link': job.get('url', 'N/A'),
            'Company Website': job.get('company_website', 'N/A'),
            'Legitimacy Score': job.get('legitimacy_score', 'N/A'),
            'Salary Range': salary_range,
            'Key Requirements Match (%)': match_pct,
            'Red Flags': red_flags_str,
            'Description Preview': desc_preview,
            'Source': source_str,
            'Employment Type': job.get('employment_type', job.get('contract_type', 'N/A')),
            'Is Remote': 'Yes' if job.get('is_remote') else 'No'
        }

    def _format_salary_range(self, job: Dict) -> str:
        """
        Format salary range for display.

        Args:
            job: Job dictionary

        Returns:
            Formatted salary string
        """
        salary_min = job.get('salary_min')
        salary_max = job.get('salary_max')
        currency = job.get('salary_currency', 'USD')

        if not salary_min and not salary_max:
            return 'Not Specified'

        # Format numbers with commas
        if salary_min and salary_max:
            return f"${salary_min:,.0f} - ${salary_max:,.0f} {currency}"
        elif salary_min:
            return f"${salary_min:,.0f}+ {currency}"
        elif salary_max:
            return f"Up to ${salary_max:,.0f} {currency}"

        return 'Not Specified'

    def export_to_json(self, jobs: List[Dict], job_title: str = 'jobs',
                      filename: Optional[str] = None) -> str:
        """
        Export jobs to JSON file.

        Args:
            jobs: List of job dictionaries
            job_title: Job title for filename
            filename: Optional custom filename

        Returns:
            Path to created JSON file
        """
        if not jobs:
            logger.warning("No jobs to export")
            return ''

        # Generate filename
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            safe_title = job_title.replace(' ', '_').replace('/', '-')
            filename = f"jobs_{safe_title}_{timestamp}.json"

        filepath = os.path.join(self.output_dir, filename)

        try:
            # Clean jobs for JSON serialization
            cleaned_jobs = []
            for job in jobs:
                cleaned_job = self._clean_job_for_json(job)
                cleaned_jobs.append(cleaned_job)

            with open(filepath, 'w', encoding='utf-8') as jsonfile:
                json.dump(cleaned_jobs, jsonfile, indent=2, default=str)

            logger.info(f"Exported {len(jobs)} jobs to {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Error exporting to JSON: {e}")
            return ''

    def _clean_job_for_json(self, job: Dict) -> Dict:
        """
        Clean job dictionary for JSON export.

        Args:
            job: Job dictionary

        Returns:
            Cleaned dictionary
        """
        cleaned = job.copy()

        # Convert datetime objects to strings
        if 'posted_date' in cleaned and isinstance(cleaned['posted_date'], datetime):
            cleaned['posted_date'] = cleaned['posted_date'].isoformat()

        # Remove raw_data field (can be very large)
        cleaned.pop('raw_data', None)

        return cleaned

    def create_summary_report(self, jobs: List[Dict]) -> Dict:
        """
        Create a summary report of job search results.

        Args:
            jobs: List of job dictionaries

        Returns:
            Summary dictionary
        """
        if not jobs:
            return {
                'total_jobs': 0,
                'message': 'No jobs found'
            }

        # Calculate statistics
        total_jobs = len(jobs)

        # Jobs by source
        sources = {}
        for job in jobs:
            source = job.get('source', 'Unknown')
            sources[source] = sources.get(source, 0) + 1

        # Average legitimacy score
        scores = [job.get('legitimacy_score', 0) for job in jobs if job.get('legitimacy_score')]
        avg_score = sum(scores) / len(scores) if scores else 0

        # Jobs by location
        locations = {}
        for job in jobs:
            location = job.get('location', 'Unknown')
            locations[location] = locations.get(location, 0) + 1

        # Remote jobs count
        remote_jobs = sum(1 for job in jobs if job.get('is_remote'))

        # Jobs with salary info
        with_salary = sum(1 for job in jobs if job.get('salary_min') or job.get('salary_max'))

        # High-quality jobs (score >= 70)
        high_quality = sum(1 for job in jobs if job.get('legitimacy_score', 0) >= 70)

        summary = {
            'total_jobs': total_jobs,
            'jobs_by_source': sources,
            'average_legitimacy_score': round(avg_score, 2),
            'jobs_by_location': locations,
            'remote_jobs': remote_jobs,
            'jobs_with_salary': with_salary,
            'high_quality_jobs': high_quality,
            'high_quality_percentage': round((high_quality / total_jobs) * 100, 1) if total_jobs > 0 else 0
        }

        return summary

    def print_summary(self, jobs: List[Dict]):
        """
        Print summary report to console.

        Args:
            jobs: List of job dictionaries
        """
        summary = self.create_summary_report(jobs)

        print("\n" + "="*60)
        print("JOB SEARCH SUMMARY")
        print("="*60)
        print(f"Total Jobs Found: {summary['total_jobs']}")
        print(f"Average Legitimacy Score: {summary['average_legitimacy_score']}/100")
        print(f"High Quality Jobs (≥70): {summary['high_quality_jobs']} ({summary['high_quality_percentage']}%)")
        print(f"Remote Jobs: {summary['remote_jobs']}")
        print(f"Jobs with Salary Info: {summary['jobs_with_salary']}")

        print("\nJobs by Source:")
        for source, count in summary['jobs_by_source'].items():
            print(f"  {source}: {count}")

        print("\nTop Locations:")
        sorted_locations = sorted(summary['jobs_by_location'].items(), key=lambda x: x[1], reverse=True)
        for location, count in sorted_locations[:5]:
            print(f"  {location}: {count}")

        print("="*60 + "\n")
