"""
Configuration file for Penny Stock Screener
Customize these settings based on your screening preferences
"""

# Penny Stock Criteria
MAX_STOCK_PRICE = 5.0  # Maximum price to be considered a penny stock (dollars)
MIN_DAILY_VOLUME = 100000  # Minimum average daily volume for liquidity

# Market Cap Thresholds (for scoring)
MARKET_CAP_THRESHOLDS = {
    'high': 10_000_000,    # $10M+ = 10 points
    'medium': 5_000_000,   # $5M+ = 7 points
    'low': 1_000_000       # $1M+ = 5 points
}

# Confidence Score Weights (max points per category)
SCORE_WEIGHTS = {
    'insider_buying': 30,           # Insider transaction activity
    'institutional_ownership': 25,  # Institutional holder interest
    'price_momentum': 20,           # Recent price movement
    'volume': 15,                   # Trading volume
    'market_cap_stability': 10      # Company size/stability
}

# SEC EDGAR Settings
SEC_BASE_URL = "https://www.sec.gov"
SEC_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (compatible; PennyStockScreener/1.0; research@example.com)',
    'Accept-Encoding': 'gzip, deflate',
    'Host': 'www.sec.gov'
}

# Form 4 Filing Settings
FORM4_LOOKBACK_DAYS = 7  # How many days back to search for Form 4 filings
FORM4_MAX_ENTRIES = 50   # Maximum number of filings to retrieve

# Insider Transaction Settings
INSIDER_LOOKBACK_DAYS = 90  # How many days back to analyze insider transactions

# Rate Limiting (seconds between requests)
REQUEST_DELAY = 0.5  # Delay between API calls to be respectful to servers
SEC_REQUEST_DELAY = 0.1  # Delay between SEC requests

# Profit Likelihood Thresholds
PROFIT_LIKELIHOOD_THRESHOLDS = {
    'high': 70,      # Score >= 70 = High likelihood
    'moderate': 50,  # Score >= 50 = Moderate likelihood
    'low': 30        # Score >= 30 = Low likelihood
                     # Score < 30 = Very Low likelihood
}

# Profit Likelihood Percentage Calculations
# These determine the percentage ranges for each category
PROFIT_PCT_RANGES = {
    'high': (75, 100),      # High: 75-100%
    'moderate': (50, 75),   # Moderate: 50-75%
    'low': (25, 50),        # Low: 25-50%
    'very_low': (0, 25)     # Very Low: 0-25%
}

# Output Settings
DEFAULT_OUTPUT_FILE = 'penny_stock_report.csv'
REPORT_TOP_N = 10  # Number of top recommendations to display

# Data Source Timeouts (seconds)
REQUEST_TIMEOUT = 10  # HTTP request timeout

# Custom Ticker Lists (optional)
# Add your own watchlists here
WATCHLIST_HIGH_VOLUME = [
    'SNDL', 'GNUS', 'ZCMD', 'CTRM', 'SIRI'
]

WATCHLIST_TECH = [
    'PLUG', 'NOK', 'BB'
]

WATCHLIST_CANNABIS = [
    'SNDL', 'TLRY', 'CGC', 'HEXO'
]

# Display Settings
CONSOLE_WIDTH = 80  # Width for console output formatting

# Debugging
DEBUG_MODE = False  # Set to True for verbose logging
LOG_FILE = 'screener.log'

# Data Validation
VALIDATE_TICKERS = True  # Validate ticker symbols before screening
SKIP_INVALID_DATA = True  # Skip stocks with incomplete data instead of erroring

# Alternative Data Sources (future expansion)
ENABLE_ALTERNATIVE_SOURCES = False
ALTERNATIVE_SOURCES = {
    'finnhub': False,
    'alpha_vantage': False,
    'polygon': False
}
