#!/usr/bin/env python3
"""
Job Finder - Find legitimate, recent job postings from multiple sources.

Usage:
    python job_finder.py --profile data_scientist
    python job_finder.py --title "Machine Learning Engineer" --location "Remote" --days 1
"""

import os
import sys
import json
import logging
import argparse
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from api_clients import AdzunaClient, JSearchClient, RemoteOKClient
from legitimacy_scorer import LegitimacyScorer
from deduplicator import JobDeduplicator
from filters import JobFilter, filter_by_date, sort_jobs
from exporter import JobExporter

# Load environment variables
load_dotenv()


def setup_logging(log_dir: str = 'logs', log_level: str = 'INFO'):
    """
    Set up logging configuration.

    Args:
        log_dir: Directory for log files
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
    """
    # Create logs directory
    os.makedirs(log_dir, exist_ok=True)

    # Generate log filename
    timestamp = datetime.now().strftime('%Y%m%d')
    log_file = os.path.join(log_dir, f'job_finder_{timestamp}.log')

    # Configure logging
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )

    return logging.getLogger(__name__)


def load_config(profile: str = None) -> dict:
    """
    Load configuration from file.

    Args:
        profile: Profile name (e.g., 'data_scientist')

    Returns:
        Configuration dictionary
    """
    config_dir = Path(__file__).parent / 'config'

    # Load profile if specified
    if profile:
        profile_file = config_dir / f'{profile}_profile.json'
        if profile_file.exists():
            with open(profile_file, 'r') as f:
                return json.load(f)
        else:
            logging.warning(f"Profile '{profile}' not found. Using default config.")

    # Load default config
    config_file = config_dir / 'config.json'
    if config_file.exists():
        with open(config_file, 'r') as f:
            return json.load(f)
    else:
        logging.error("No configuration file found!")
        sys.exit(1)


def search_all_sources(config: dict, logger: logging.Logger) -> list:
    """
    Search all available job sources.

    Args:
        config: Configuration dictionary
        logger: Logger instance

    Returns:
        Combined list of jobs from all sources
    """
    all_jobs = []
    job_title = config.get('job_title', 'Data Scientist')
    locations = config.get('locations', ['Remote'])
    max_days_old = config.get('max_days_old', 2)
    rate_limit_delay = config.get('rate_limit_delay', 1.0)

    # Initialize API clients
    clients = []

    # Adzuna
    if os.getenv('ADZUNA_APP_ID') and os.getenv('ADZUNA_API_KEY'):
        clients.append(AdzunaClient(rate_limit_delay=rate_limit_delay))
    else:
        logger.warning("Adzuna credentials not found, skipping...")

    # JSearch
    if os.getenv('RAPIDAPI_KEY'):
        clients.append(JSearchClient(rate_limit_delay=rate_limit_delay))
    else:
        logger.warning("RapidAPI key not found, skipping JSearch...")

    # RemoteOK (no auth required)
    clients.append(RemoteOKClient(rate_limit_delay=rate_limit_delay))

    if not clients:
        logger.error("No API clients available. Please configure at least one API key.")
        return []

    # Search each source
    for client in clients:
        logger.info(f"Searching {client.get_source_name()}...")

        for location in locations:
            try:
                jobs = client.search_jobs(
                    job_title=job_title,
                    location=location,
                    max_days_old=max_days_old
                )
                all_jobs.extend(jobs)
                logger.info(f"Found {len(jobs)} jobs from {client.get_source_name()} in {location}")

            except Exception as e:
                logger.error(f"Error searching {client.get_source_name()}: {e}")
                continue

        # Close client connection
        client.close()

    logger.info(f"Total jobs found from all sources: {len(all_jobs)}")
    return all_jobs


def main():
    """Main execution function."""
    # Parse command-line arguments
    parser = argparse.ArgumentParser(description='Find legitimate recent job postings')
    parser.add_argument('--profile', type=str, help='Profile name (e.g., data_scientist)')
    parser.add_argument('--title', type=str, help='Job title to search for')
    parser.add_argument('--location', type=str, help='Location to search in')
    parser.add_argument('--days', type=int, help='Maximum days old for postings')
    parser.add_argument('--min-score', type=int, help='Minimum legitimacy score (0-100)')
    parser.add_argument('--output', type=str, help='Output filename (without extension)')
    parser.add_argument('--log-level', type=str, default='INFO',
                       choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       help='Logging level')

    args = parser.parse_args()

    # Setup logging
    logger = setup_logging(log_level=args.log_level)
    logger.info("="*60)
    logger.info("Job Finder Starting")
    logger.info("="*60)

    # Load configuration
    config = load_config(profile=args.profile)

    # Override config with command-line arguments
    if args.title:
        config['job_title'] = args.title
    if args.location:
        config['locations'] = [args.location]
    if args.days:
        config['max_days_old'] = args.days
    if args.min_score:
        config['minimum_legitimacy_score'] = args.min_score

    logger.info(f"Job Title: {config.get('job_title')}")
    logger.info(f"Locations: {', '.join(config.get('locations', []))}")
    logger.info(f"Max Days Old: {config.get('max_days_old')}")
    logger.info(f"Min Legitimacy Score: {config.get('minimum_legitimacy_score', 50)}")

    # Search all sources
    logger.info("\n" + "-"*60)
    logger.info("SEARCHING JOB SOURCES")
    logger.info("-"*60)
    all_jobs = search_all_sources(config, logger)

    if not all_jobs:
        logger.warning("No jobs found from any source.")
        return

    # Deduplicate jobs
    logger.info("\n" + "-"*60)
    logger.info("DEDUPLICATING JOBS")
    logger.info("-"*60)
    deduplicator = JobDeduplicator(similarity_threshold=0.85)
    unique_jobs = deduplicator.deduplicate(all_jobs)

    # Score jobs for legitimacy
    logger.info("\n" + "-"*60)
    logger.info("SCORING JOB LEGITIMACY")
    logger.info("-"*60)
    blocked_domains_file = Path(__file__).parent / 'config' / 'blocked_domains.txt'
    scorer = LegitimacyScorer(blocked_domains_file=str(blocked_domains_file))

    scored_jobs = []
    for job in unique_jobs:
        score, red_flags = scorer.score_job(job)
        job['legitimacy_score'] = score
        job['red_flags'] = red_flags
        scored_jobs.append(job)

    # Filter by minimum score
    min_score = config.get('minimum_legitimacy_score', 50)
    filtered_jobs = [job for job in scored_jobs if job['legitimacy_score'] >= min_score]
    logger.info(f"Jobs passing legitimacy filter (>={min_score}): {len(filtered_jobs)}")

    if not filtered_jobs:
        logger.warning(f"No jobs found with legitimacy score >= {min_score}")
        return

    # Apply additional filters
    logger.info("\n" + "-"*60)
    logger.info("APPLYING FILTERS")
    logger.info("-"*60)
    job_filter = JobFilter(config)
    filtered_jobs = job_filter.filter_jobs(filtered_jobs)

    # Calculate match percentages
    for job in filtered_jobs:
        match_pct = job_filter.calculate_match_percentage(job)
        job['match_percentage'] = match_pct

    # Sort jobs by legitimacy score
    sorted_jobs = sort_jobs(filtered_jobs, sort_by='legitimacy_score')

    # Export results
    logger.info("\n" + "-"*60)
    logger.info("EXPORTING RESULTS")
    logger.info("-"*60)
    exporter = JobExporter(output_dir='output')

    # Export to CSV
    csv_file = exporter.export_to_csv(
        sorted_jobs,
        job_title=config.get('job_title', 'jobs'),
        filename=args.output + '.csv' if args.output else None
    )

    # Export to JSON
    json_file = exporter.export_to_json(
        sorted_jobs,
        job_title=config.get('job_title', 'jobs'),
        filename=args.output + '.json' if args.output else None
    )

    # Print summary
    exporter.print_summary(sorted_jobs)

    logger.info(f"\nCSV file: {csv_file}")
    logger.info(f"JSON file: {json_file}")

    logger.info("\n" + "="*60)
    logger.info("Job Finder Complete!")
    logger.info("="*60)


if __name__ == '__main__':
    main()
