# Job Finder Automation Guide

This guide shows you how to automatically run Job Finder on a schedule, so you get fresh job listings delivered daily without manual intervention.

## Table of Contents

1. [Option A: Cron (Linux/Mac)](#option-a-cron-linuxmac)
2. [Option B: Task Scheduler (Windows)](#option-b-task-scheduler-windows)
3. [Option C: Python Scheduler (Cross-Platform)](#option-c-python-scheduler-cross-platform)
4. [Email Notifications (Optional)](#email-notifications-optional)
5. [Troubleshooting](#troubleshooting)

---

## Option A: Cron (Linux/Mac)

**Pros**: Native to Linux/Mac, reliable, minimal overhead
**Cons**: Linux/Mac only, requires cron knowledge

### Setup Steps

#### 1. Make sure script is executable

```bash
chmod +x /path/to/job-finder/job_finder.py
```

#### 2. Test your command manually

```bash
cd /path/to/job-finder
python3 job_finder.py --profile data_scientist
```

Ensure it runs successfully before automating.

#### 3. Create a wrapper script

Create `run_job_finder.sh`:

```bash
#!/bin/bash

# Navigate to job finder directory
cd /path/to/job-finder

# Activate virtual environment (if using one)
# source venv/bin/activate

# Run job finder
python3 job_finder.py --profile data_scientist

# Optional: Run for product designer too
# python3 job_finder.py --profile product_designer
```

Make it executable:

```bash
chmod +x run_job_finder.sh
```

#### 4. Edit crontab

```bash
crontab -e
```

Add one of these lines:

```bash
# Run every day at 8:00 AM
0 8 * * * /path/to/job-finder/run_job_finder.sh >> /path/to/job-finder/logs/cron.log 2>&1

# Run Monday-Friday at 8:00 AM
0 8 * * 1-5 /path/to/job-finder/run_job_finder.sh >> /path/to/job-finder/logs/cron.log 2>&1

# Run every 12 hours
0 */12 * * * /path/to/job-finder/run_job_finder.sh >> /path/to/job-finder/logs/cron.log 2>&1
```

#### 5. Verify cron job

```bash
# List your cron jobs
crontab -l

# Check cron log
tail -f /path/to/job-finder/logs/cron.log
```

### Cron Time Format Reference

```
* * * * *
│ │ │ │ │
│ │ │ │ └─── Day of week (0-7, Sunday = 0 or 7)
│ │ │ └───── Month (1-12)
│ │ └─────── Day of month (1-31)
│ └───────── Hour (0-23)
└─────────── Minute (0-59)
```

**Examples**:
- `0 8 * * *` - Daily at 8:00 AM
- `0 9,17 * * 1-5` - 9 AM and 5 PM, Monday-Friday
- `*/30 * * * *` - Every 30 minutes

---

## Option B: Task Scheduler (Windows)

**Pros**: Native to Windows, GUI-based, easy to configure
**Cons**: Windows only

### Setup Steps

#### 1. Create a batch file

Create `run_job_finder.bat`:

```batch
@echo off
cd /d C:\path\to\job-finder

REM Activate virtual environment (if using one)
REM call venv\Scripts\activate

python job_finder.py --profile data_scientist

REM Optional: Run for product designer too
REM python job_finder.py --profile product_designer

pause
```

#### 2. Test the batch file

Double-click `run_job_finder.bat` to ensure it runs successfully.

#### 3. Open Task Scheduler

- Press `Win + R`
- Type `taskschd.msc`
- Press Enter

#### 4. Create a new task

1. Click **"Create Basic Task"** in the right panel
2. **Name**: "Job Finder Daily Run"
3. **Description**: "Automatically search for new jobs daily"
4. Click **Next**

#### 5. Set the trigger

1. Select **"Daily"**
2. Click **Next**
3. Set start time (e.g., 8:00 AM)
4. Recur every **1** days
5. Click **Next**

#### 6. Set the action

1. Select **"Start a program"**
2. Click **Next**
3. **Program/script**: Browse to `run_job_finder.bat`
4. Click **Next**

#### 7. Review and finish

1. Review your settings
2. Check **"Open the Properties dialog..."**
3. Click **Finish**

#### 8. Advanced settings (Properties dialog)

**General Tab**:
- Check **"Run whether user is logged on or not"** (optional)
- Check **"Run with highest privileges"** (if needed)

**Triggers Tab**:
- Ensure your schedule is correct

**Actions Tab**:
- Verify the batch file path

**Conditions Tab**:
- Uncheck **"Start the task only if the computer is on AC power"** (for laptops)

**Settings Tab**:
- Check **"Run task as soon as possible after a scheduled start is missed"**

#### 9. Test the task

- Right-click your task
- Select **"Run"**
- Check `output/` folder for results

---

## Option C: Python Scheduler (Cross-Platform)

**Pros**: Cross-platform, Python-based, programmable
**Cons**: Requires Python to be running, more complex

### Setup Steps

#### 1. Install schedule library

```bash
pip install schedule
```

(Already in `requirements.txt`)

#### 2. Create scheduler script

Create `scheduler.py` in the job-finder directory:

```python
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

# Load environment variables
load_dotenv()

# Setup logging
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
            ['python', 'job_finder.py', '--profile', profile],
            capture_output=True,
            text=True,
            timeout=600  # 10 minute timeout
        )

        if result.returncode == 0:
            logger.info(f"Job search completed successfully for {profile}")
        else:
            logger.error(f"Job search failed for {profile}: {result.stderr}")

    except subprocess.TimeoutExpired:
        logger.error(f"Job search timed out for {profile}")
    except Exception as e:
        logger.error(f"Error running job search for {profile}: {e}")


def run_all_profiles():
    """Run job searches for all configured profiles."""
    profiles = ['data_scientist', 'product_designer']

    for profile in profiles:
        run_job_search(profile)
        # Wait between profiles to avoid API rate limits
        time.sleep(60)


def main():
    """Main scheduler loop."""
    logger.info("Job Finder Scheduler started")

    # Schedule daily at 8:00 AM
    schedule.every().day.at("08:00").do(run_all_profiles)

    # Alternative scheduling options:

    # Run every 12 hours
    # schedule.every(12).hours.do(run_all_profiles)

    # Run on specific days at specific times
    # schedule.every().monday.at("09:00").do(run_all_profiles)
    # schedule.every().wednesday.at("09:00").do(run_all_profiles)
    # schedule.every().friday.at("09:00").do(run_all_profiles)

    logger.info("Schedule configured. Waiting for scheduled times...")
    logger.info(f"Next run: {schedule.next_run()}")

    # Run immediately on start (optional)
    # run_all_profiles()

    # Keep running
    while True:
        schedule.run_pending()
        time.sleep(60)  # Check every minute


if __name__ == '__main__':
    main()
```

#### 3. Make it executable

```bash
chmod +x scheduler.py
```

#### 4. Test the scheduler

```bash
python scheduler.py
```

Leave it running in a terminal to test. Press Ctrl+C to stop.

#### 5. Run in background (Linux/Mac)

```bash
# Run in background
nohup python scheduler.py &

# Check if running
ps aux | grep scheduler.py

# Stop scheduler
pkill -f scheduler.py
```

#### 6. Run as service (Linux)

Create `/etc/systemd/system/job-finder.service`:

```ini
[Unit]
Description=Job Finder Scheduler
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/job-finder
ExecStart=/usr/bin/python3 /path/to/job-finder/scheduler.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl daemon-reload
sudo systemctl enable job-finder
sudo systemctl start job-finder
sudo systemctl status job-finder
```

---

## Email Notifications (Optional)

Get notified when high-quality jobs are found!

### Setup

#### 1. Add to .env file

```bash
EMAIL_SENDER=your_email@gmail.com
EMAIL_PASSWORD=your_app_specific_password
EMAIL_RECIPIENT=notification_recipient@email.com
```

**Note**: For Gmail, use an [App Password](https://support.google.com/accounts/answer/185833), not your regular password.

#### 2. Create notification script

Create `src/notifier.py`:

```python
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict

def send_email_notification(jobs: List[Dict], threshold: int = 85):
    """
    Send email notification for high-quality jobs.

    Args:
        jobs: List of job dictionaries
        threshold: Minimum legitimacy score to notify
    """
    # Filter high-quality jobs
    high_quality = [j for j in jobs if j.get('legitimacy_score', 0) >= threshold]

    if not high_quality:
        return

    # Email configuration
    sender = os.getenv('EMAIL_SENDER')
    password = os.getenv('EMAIL_PASSWORD')
    recipient = os.getenv('EMAIL_RECIPIENT')

    if not all([sender, password, recipient]):
        return

    # Create message
    msg = MIMEMultipart('alternative')
    msg['Subject'] = f'Job Finder: {len(high_quality)} High-Quality Jobs Found'
    msg['From'] = sender
    msg['To'] = recipient

    # HTML body
    html = f"""
    <html>
      <body>
        <h2>Found {len(high_quality)} high-quality job postings!</h2>
        <p>Jobs with legitimacy score ≥ {threshold}:</p>
        <ul>
    """

    for job in high_quality[:10]:  # Top 10
        html += f"""
          <li>
            <strong>{job.get('title')}</strong> at {job.get('company')}<br>
            Score: {job.get('legitimacy_score')}/100<br>
            <a href="{job.get('url')}">Apply Now</a>
          </li>
        """

    html += """
        </ul>
      </body>
    </html>
    """

    msg.attach(MIMEText(html, 'html'))

    # Send email
    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(sender, password)
            server.send_message(msg)
    except Exception as e:
        print(f"Failed to send email: {e}")
```

#### 3. Add to job_finder.py

Add at the end of `main()`:

```python
from src.notifier import send_email_notification

# ... existing code ...

# Send notifications
send_email_notification(sorted_jobs, threshold=85)
```

---

## Troubleshooting

### Cron job not running

**Check**:
```bash
# Verify cron service is running
systemctl status cron  # or crond on some systems

# Check cron logs
tail -f /var/log/syslog | grep CRON

# Verify script permissions
ls -l run_job_finder.sh
```

**Fix**:
- Ensure full paths in crontab (don't use relative paths)
- Check script has execute permissions
- Verify Python path: `which python3`

### Windows Task not executing

**Check**:
- Event Viewer → Task Scheduler logs
- Verify batch file runs when double-clicked
- Check user account has proper permissions

**Fix**:
- Run with highest privileges
- Use full paths in batch file
- Test with "Run whether user is logged on or not"

### Python scheduler stops

**Check**:
```bash
# Check if process is running
ps aux | grep scheduler.py

# Check logs
tail -f logs/scheduler.log
```

**Fix**:
- Use `nohup` or run as system service
- Check for Python errors in logs
- Ensure virtual environment is activated (if used)

### No jobs in output

**Check**:
- Review `logs/job_finder_YYYYMMDD.log`
- Verify API keys in `.env`
- Test manual run: `python job_finder.py --profile data_scientist`

**Fix**:
- Ensure `.env` file is in correct directory
- Check API rate limits
- Verify internet connection

---

## Comparison Table

| Feature | Cron | Task Scheduler | Python Scheduler |
|---------|------|----------------|------------------|
| Platform | Linux/Mac | Windows | Cross-platform |
| Complexity | Low | Low | Medium |
| GUI | No | Yes | No |
| Flexibility | Medium | Medium | High |
| Dependencies | None | None | Python always running |
| Best For | Linux servers | Windows desktops | Development/Testing |

---

## Recommendations

- **Linux/Mac Users**: Use Cron (simplest and most reliable)
- **Windows Users**: Use Task Scheduler (native and GUI-based)
- **Developers**: Use Python Scheduler (most flexible and programmable)

---

## Next Steps

1. Choose your preferred automation method
2. Set up the schedule (daily at 8 AM recommended)
3. Test it manually first
4. Check output folder after first automated run
5. Optionally set up email notifications

**Happy automated job hunting! 🚀**
