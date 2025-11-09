#!/usr/bin/env python3
"""
Automated Job Finder Scheduler
Runs job searches on a configured schedule.
"""

import os
import schedule
import time
import logging
from datetime import datetime
from dotenv import load_dotenv
import subprocess
import sys

# Load environment variables
load_dotenv()

# Setup logging
os.makedirs('logs', exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/scheduler.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def run_job_search(profile='data_scientist'):
    """
    Run job finder with specified profile.

    Args:
        profile: Profile name to use
    """
    logger.info(f"Starting job search for profile: {profile}")

    try:
        # Run job_finder.py
        result = subprocess.run(
            [sys.executable, 'job_finder.py', '--profile', profile],
            capture_output=True,
            text=True,
            timeout=600  # 10 minute timeout
        )

        if result.returncode == 0:
            logger.info(f"Job search completed successfully for {profile}")
            logger.info(f"Output preview:\n{result.stdout[-500:]}")  # Last 500 chars
        else:
            logger.error(f"Job search failed for {profile}")
            logger.error(f"Error: {result.stderr}")

    except subprocess.TimeoutExpired:
        logger.error(f"Job search timed out for {profile}")
    except Exception as e:
        logger.error(f"Error running job search for {profile}: {e}")


def run_all_profiles():
    """Run job searches for all configured profiles."""
    # List of profiles to run
    profiles = ['data_scientist', 'product_designer']

    logger.info(f"Running job searches for {len(profiles)} profiles")

    for i, profile in enumerate(profiles, 1):
        logger.info(f"Profile {i}/{len(profiles)}: {profile}")
        run_job_search(profile)

        # Wait between profiles to avoid API rate limits
        if i < len(profiles):
            logger.info("Waiting 60 seconds before next profile...")
            time.sleep(60)

    logger.info("All profiles completed")


def main():
    """Main scheduler loop."""
    logger.info("="*60)
    logger.info("Job Finder Scheduler Started")
    logger.info("="*60)

    # Configure schedule
    # Default: Daily at 8:00 AM
    schedule.every().day.at("08:00").do(run_all_profiles)

    # Alternative scheduling options (uncomment to use):

    # Run every 12 hours
    # schedule.every(12).hours.do(run_all_profiles)

    # Run on specific days at specific times
    # schedule.every().monday.at("09:00").do(run_all_profiles)
    # schedule.every().wednesday.at("09:00").do(run_all_profiles)
    # schedule.every().friday.at("09:00").do(run_all_profiles)

    # Run every day at multiple times
    # schedule.every().day.at("08:00").do(run_all_profiles)
    # schedule.every().day.at("20:00").do(run_all_profiles)

    logger.info("Schedule configured:")
    logger.info("  - Daily at 08:00 AM")
    logger.info(f"Next scheduled run: {schedule.next_run()}")
    logger.info("-"*60)

    # Optional: Run immediately on start (uncomment to enable)
    # logger.info("Running initial job search now...")
    # run_all_profiles()

    # Keep running
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    except KeyboardInterrupt:
        logger.info("\nScheduler stopped by user")
        logger.info("="*60)
    except Exception as e:
        logger.error(f"Scheduler error: {e}")
        raise


if __name__ == '__main__':
    main()
