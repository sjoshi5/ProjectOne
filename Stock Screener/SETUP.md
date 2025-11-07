# Setup Instructions

## Quick Start

1. **Install Dependencies**

```bash
pip install requests beautifulsoup4 pandas yfinance lxml
```

Or use the requirements file:

```bash
pip install -r requirements.txt
```

2. **Run the Screener**

Interactive mode:
```bash
python penny_stock_screener.py
```

Example scripts:
```bash
python example_screen.py
```

Quick test:
```bash
python test_screener.py
```

## Troubleshooting

### Installation Issues

If you encounter issues installing packages, try:

```bash
pip install --upgrade pip
pip install --upgrade setuptools wheel
pip install -r requirements.txt
```

### Python Version

This screener requires Python 3.7 or higher. Check your version:

```bash
python --version
```

### Virtual Environment (Recommended)

It's recommended to use a virtual environment:

```bash
# Create virtual environment
python -m venv venv

# Activate (Linux/Mac)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## First Run

For your first run, we recommend:

1. Start with the example script to understand the output:
```bash
python example_screen.py
```

2. Choose option 1 (screen popular penny stocks) as it's faster

3. Review the generated CSV file with your results

4. Once comfortable, try option 2 to scan SEC filings

## Usage Tips

1. **Be Patient**: Screening takes time due to API rate limits
2. **Start Small**: Test with a small list of tickers first
3. **Review Results**: Always verify data independently before trading
4. **Respect APIs**: The script includes delays to respect SEC and Yahoo Finance

## Data Sources

- **SEC EDGAR**: Requires no API key, but has rate limits
- **Yahoo Finance**: Free data through yfinance library

## Need Help?

Check the main README.md for detailed documentation and examples.
