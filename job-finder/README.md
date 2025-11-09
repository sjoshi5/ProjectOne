# Job Finder - Find Legitimate Recent Job Postings

A Python-based tool that searches multiple job boards to find legitimate, recently posted positions while filtering out ghost jobs and fake postings. Prioritizes jobs with evidence of real hiring activity.

## Features

- **Multi-Source Aggregation**: Searches multiple job boards (Adzuna, JSearch/LinkedIn/Indeed, RemoteOK)
- **Legitimacy Scoring**: Scores each job posting (0-100) based on quality signals
- **Smart Deduplication**: Removes duplicate postings found across multiple platforms
- **Advanced Filtering**: Filter by experience level, location, skills, education, and more
- **Recent Postings Only**: Focus on jobs posted within 1-2 days (configurable)
- **CSV/JSON Export**: Export results with clickable links ready for application tracking
- **Profile System**: Easy switching between different job searches (Data Scientist, Product Designer, etc.)

## Quick Start

### 1. Installation

```bash
cd job-finder
pip install -r requirements.txt
```

### 2. Set Up API Keys

Copy `.env.example` to `.env` and add your API keys:

```bash
cp .env.example .env
```

Edit `.env` with your API keys:

```bash
# Required for best results
ADZUNA_APP_ID=your_app_id_here
ADZUNA_API_KEY=your_api_key_here
RAPIDAPI_KEY=your_rapidapi_key_here
```

**Where to get API keys:**

- **Adzuna**: Free tier (250 calls/month) at https://developer.adzuna.com/
- **JSearch/RapidAPI**: Free tier available at https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch
- **RemoteOK**: No API key needed (public API)

### 3. Run Your First Search

Using a profile (recommended):

```bash
python job_finder.py --profile data_scientist
```

Custom search:

```bash
python job_finder.py --title "Machine Learning Engineer" --location "Remote" --days 1
```

## Usage Examples

### Search for Data Scientist Jobs (Using Profile)

```bash
python job_finder.py --profile data_scientist
```

### Search for Product Designer Jobs

```bash
python job_finder.py --profile product_designer
```

### Custom Search with Specific Parameters

```bash
python job_finder.py \
  --title "Senior Software Engineer" \
  --location "New York" \
  --days 2 \
  --min-score 70
```

### Search Multiple Locations

Edit the profile's JSON file to include multiple locations:

```json
"locations": [
  "Remote",
  "New York, NY",
  "Charlotte, NC",
  "Seattle, WA"
]
```

## Configuration

### Profile System

Profiles are stored in `config/` directory:

- `data_scientist_profile.json` - Data Science positions
- `product_designer_profile.json` - Product Design positions
- `config.json` - Default configuration

### Creating Custom Profiles

Create a new file: `config/your_profile_name.json`

```json
{
  "profile_name": "Your Profile",
  "job_title": "Your Job Title",
  "alternative_titles": [
    "Alternative Title 1",
    "Alternative Title 2"
  ],
  "required_skills": [
    "skill1",
    "skill2"
  ],
  "locations": [
    "Remote",
    "City, State"
  ],
  "max_days_old": 2,
  "minimum_legitimacy_score": 50
}
```

Then run:

```bash
python job_finder.py --profile your_profile_name
```

## Understanding Legitimacy Scores

Jobs are scored 0-100 based on quality signals:

### High Value Signals (+points)
- Direct company website application (+20)
- Detailed job description with specific requirements (+15)
- Salary range provided (+10)
- Specific team/department mentioned (+10)
- Recent posting (1-2 days old) (+5)

### Negative Signals (-points)
- Generic/template description (-20)
- Spam keywords ("urgent", "rockstar", "ninja") (-15)
- Vague experience requirements (-15)
- Short description (-10)
- No valid application URL (-20)

### Recommended Thresholds
- **≥ 70**: High-quality, likely legitimate postings
- **50-69**: Moderate quality, review carefully
- **< 50**: Low quality or suspicious

## Output Files

### CSV Export

Located in `output/` directory:

- **Filename Format**: `jobs_[title]_[YYYYMMDD]_[HHMMSS].csv`
- **Columns**: Job Title, Company, Location, Posting Date, Days Old, Application Link, Company Website, Legitimacy Score, Salary Range, Match %, Red Flags, Description Preview, Source

### JSON Export

Complete job data with all fields for programmatic processing.

## Command-Line Options

```bash
python job_finder.py [OPTIONS]

Options:
  --profile PROFILE       Use a saved profile (e.g., data_scientist)
  --title TITLE          Job title to search for
  --location LOCATION    Location to search in
  --days DAYS           Maximum days old (default: 2)
  --min-score SCORE     Minimum legitimacy score (default: 50)
  --output FILENAME     Custom output filename (without extension)
  --log-level LEVEL     Logging level (DEBUG|INFO|WARNING|ERROR)
```

## Logs

Logs are stored in `logs/` directory:

- **Filename Format**: `job_finder_YYYYMMDD.log`
- **Contents**: API calls, filtering results, errors, warnings

## Project Structure

```
job-finder/
├── config/                    # Configuration files
│   ├── config.json           # Default configuration
│   ├── data_scientist_profile.json
│   ├── product_designer_profile.json
│   └── blocked_domains.txt   # Blocked/scam domains
├── src/                      # Source code
│   ├── api_clients/          # API client implementations
│   │   ├── base_client.py
│   │   ├── adzuna_client.py
│   │   ├── jsearch_client.py
│   │   └── remoteok_client.py
│   ├── legitimacy_scorer.py  # Job legitimacy scoring
│   ├── deduplicator.py       # Duplicate detection
│   ├── filters.py            # Job filtering logic
│   └── exporter.py           # Export to CSV/JSON
├── output/                   # Generated CSV/JSON files
├── logs/                     # Log files
├── job_finder.py            # Main script
├── requirements.txt         # Python dependencies
├── .env.example            # Example environment variables
├── README.md               # This file
└── AUTOMATION_GUIDE.md     # Automation instructions
```

## Troubleshooting

### No Jobs Found

1. **Check API Keys**: Ensure `.env` file has valid API keys
2. **Broaden Search**: Increase `max_days_old` or try different locations
3. **Lower Score Threshold**: Use `--min-score 30` for testing
4. **Check Logs**: Review `logs/` for API errors

### Too Many Low-Quality Jobs

1. **Increase Min Score**: Use `--min-score 70` for higher quality
2. **Update Blocked Domains**: Add spammy sites to `config/blocked_domains.txt`
3. **Refine Profile**: Add more `required_skills` to filter better

### API Rate Limits

- **Adzuna**: 250 calls/month (free tier)
- **RapidAPI/JSearch**: Check your plan limits
- **RemoteOK**: Public API, slower rate recommended (2s delay)

Adjust `rate_limit_delay` in config to avoid hitting limits:

```json
{
  "rate_limit_delay": 2.0
}
```

## Adding New Job Sources

1. Create new client in `src/api_clients/`
2. Inherit from `BaseAPIClient`
3. Implement `search_jobs()` and `get_source_name()`
4. Add to `job_finder.py` in `search_all_sources()`

Example:

```python
from api_clients import YourNewClient

# In search_all_sources()
if os.getenv('YOUR_API_KEY'):
    clients.append(YourNewClient())
```

## Best Practices

1. **Run Daily**: Set up automation (see AUTOMATION_GUIDE.md)
2. **Review Scores**: Focus on jobs with scores ≥ 70
3. **Check Red Flags**: Review warnings before applying
4. **Verify Links**: Always check company website directly
5. **Track Applications**: Use CSV to track which jobs you've applied to

## Privacy & Ethics

- **Legal APIs Only**: Uses official APIs and public data
- **Respects Rate Limits**: Built-in delays and retry logic
- **No Scraping Violations**: Does not violate robots.txt
- **Personal Use**: Intended for individual job searching

## Support

For issues or questions:

1. Check `logs/` for error details
2. Review this README and AUTOMATION_GUIDE.md
3. Verify API keys in `.env`
4. Ensure dependencies are installed: `pip install -r requirements.txt`

## License

MIT License - Free for personal use.

## Future Enhancements

Potential features to add:

- Email/Slack notifications for high-scoring jobs
- Company research summary (Glassdoor, GitHub activity)
- Application tracking (mark as applied, interview, etc.)
- Browser extension integration
- Statistical dashboard and trends

---

**Happy job hunting! 🎯**
