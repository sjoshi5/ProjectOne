# Penny Stock Screener - Large Buyer Activity Tracker

## Overview
This Python tool screens penny stocks (stocks priced under $5) based on significant institutional and insider buying activity. It analyzes publicly available SEC filings and market data to identify potential trading opportunities with confidence scores.

## Features

- **SEC Form 4 Analysis**: Scrapes recent insider transaction filings
- **Institutional Ownership Tracking**: Identifies stocks with institutional interest
- **Confidence Scoring**: Proprietary algorithm scoring opportunities 0-100
- **Profit Likelihood Assessment**: Categorizes stocks by profit potential (High/Moderate/Low/Very Low)
- **Automated Screening**: Filters by price, volume, and market cap criteria
- **Detailed Reports**: Generates CSV reports with comprehensive metrics

## Data Sources

1. **SEC EDGAR Database**: Form 4 filings (insider transactions)
2. **Yahoo Finance**: Stock prices, volume, institutional holders
3. **Real-time Market Data**: Current prices and volume metrics

## Confidence Scoring Algorithm

The screener uses a 100-point scoring system based on:

| Factor | Max Points | Description |
|--------|------------|-------------|
| Insider Buying | 30 | Recent insider purchase transactions |
| Institutional Ownership | 25 | Number of institutional holders |
| Price Momentum | 20 | 5-day price change percentage |
| Volume | 15 | Average daily trading volume |
| Market Cap Stability | 10 | Company market capitalization |

### Profit Likelihood Categories

- **High (70-100)**: 75-100% likelihood
- **Moderate (50-69)**: 50-75% likelihood
- **Low (30-49)**: 25-50% likelihood
- **Very Low (<30)**: <25% likelihood

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Option 1: Interactive Mode

```bash
python penny_stock_screener.py
```

Follow the prompts to:
1. Scan recent SEC Form 4 filings automatically
2. Provide a custom list of tickers to screen

### Option 2: Programmatic Usage

```python
from penny_stock_screener import PennyStockScreener

# Initialize screener
screener = PennyStockScreener(
    max_price=5.0,        # Maximum stock price
    min_volume=100000     # Minimum daily volume
)

# Screen stocks from SEC filings
df = screener.screen_stocks(use_sec_filings=True)

# Or screen specific tickers
df = screener.screen_stocks(
    tickers=['SNDL', 'GNUS', 'ZCMD'],
    use_sec_filings=False
)

# Generate report
screener.generate_report(df, output_file='my_report.csv')
```

### Option 3: Quick Screen with Example Script

```bash
python example_screen.py
```

## Output Format

The screener generates a CSV file with the following columns:

- **Ticker**: Stock symbol
- **Company**: Company name
- **Current Price**: Latest stock price
- **Avg Volume**: Average daily trading volume
- **Market Cap**: Company market capitalization
- **Sector**: Industry sector
- **5-Day Change %**: Recent price momentum
- **Insider Buys**: Number of insider purchase transactions
- **Institutional Holders**: Number of institutional investors
- **Confidence Score**: Overall score (0-100)
- **Profit Likelihood**: Category (High/Moderate/Low/Very Low)
- **Profit Likelihood %**: Numerical percentage

## Example Output

```
PENNY STOCK SCREENER REPORT
================================================================================

Total stocks screened: 15
High confidence opportunities (≥70): 3
Moderate confidence opportunities (50-69): 5

--------------------------------------------------------------------------------
TOP RECOMMENDATIONS:
--------------------------------------------------------------------------------

SNDL - Sundial Growers Inc.
  Price: $2.45 | Market Cap: $1,234,567,890
  Confidence Score: 78.5/100
  Profit Likelihood: High (85.2%)
  Insider Buys: 3 | Institutional Holders: 45
  5-Day Momentum: +12.3%
  Score Breakdown:
    - Insider Buying: 28/30
    - Institutional Ownership: 22/25
    - Price Momentum: 18/20
    - Volume: 14/15
    - Market Cap Stability: 10/10
```

## Configuration

You can customize the screener parameters:

```python
screener = PennyStockScreener(
    max_price=3.0,        # Lower threshold for penny stocks
    min_volume=50000      # Lower minimum volume requirement
)
```

## Important Notes

### Rate Limiting
- The script includes rate limiting to respect SEC and Yahoo Finance servers
- Screening large lists may take time (approximately 1-2 seconds per stock)

### Data Accuracy
- Data is pulled from public sources and may have delays
- Always verify information independently before trading

### SEC EDGAR Access
- The script uses SEC's public EDGAR database
- Requires appropriate User-Agent headers (included in code)
- Review SEC's fair use policy: https://www.sec.gov/os/accessing-edgar-data

## Disclaimer

**This tool is for educational and research purposes only.**

- NOT financial advice
- NOT a recommendation to buy or sell securities
- Past performance does not guarantee future results
- Penny stocks are highly volatile and risky
- Always conduct thorough research before investing
- Consult with a licensed financial advisor

## Legal Considerations

- All data is scraped from publicly available sources
- Complies with SEC fair access guidelines
- Users are responsible for their own trading decisions
- No warranty or guarantee of accuracy

## Troubleshooting

### Common Issues

1. **No stocks found**: Try adjusting `max_price` or `min_volume` parameters
2. **Connection errors**: Check internet connection and SEC.gov availability
3. **Rate limiting errors**: Increase `time.sleep()` delays in the code
4. **Missing data**: Some stocks may not have complete data available

### Dependencies

Make sure all required packages are installed:
```bash
pip install --upgrade requests beautifulsoup4 pandas yfinance lxml
```

## Contributing

This is an open-source educational project. Suggestions and improvements are welcome.

## License

This project is provided as-is for educational purposes. Use at your own risk.

## Version History

- **v1.0.0** (2025): Initial release with Form 4 scraping and confidence scoring

## Contact

For questions or issues, please refer to the project repository.
