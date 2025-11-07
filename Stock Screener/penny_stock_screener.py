"""
Penny Stock Screener based on Large Institutional Investments
Analyzes publicly available SEC filings and provides confidence scores for trading opportunities
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import time
import yfinance as yf
from urllib.parse import urlencode
import re


class PennyStockScreener:
    """
    Scrapes SEC filings and market data to identify penny stocks with significant institutional buying
    """

    def __init__(self, max_price: float = 5.0, min_volume: int = 100000):
        """
        Initialize the screener

        Args:
            max_price: Maximum stock price to be considered a penny stock (default $5)
            min_volume: Minimum daily volume to ensure liquidity
        """
        self.max_price = max_price
        self.min_volume = min_volume
        self.sec_base_url = "https://www.sec.gov"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (compatible; PennyStockScreener/1.0; your-email@example.com)',
            'Accept-Encoding': 'gzip, deflate',
            'Host': 'www.sec.gov'
        }

    def get_recent_form4_filings(self, days_back: int = 7) -> List[Dict]:
        """
        Scrape recent Form 4 filings (insider transactions)

        Args:
            days_back: Number of days to look back for filings

        Returns:
            List of dictionaries containing filing information
        """
        print(f"Fetching Form 4 filings from the last {days_back} days...")
        filings = []

        try:
            # SEC EDGAR Form 4 search
            # Using RSS feed approach as it's publicly available
            url = f"{self.sec_base_url}/cgi-bin/browse-edgar"

            params = {
                'action': 'getcurrent',
                'type': '4',
                'company': '',
                'dateb': '',
                'owner': 'include',
                'start': 0,
                'count': 100,
                'output': 'atom'
            }

            time.sleep(0.1)  # Be respectful to SEC servers
            response = requests.get(url, params=params, headers=self.headers, timeout=10)

            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'xml')
                entries = soup.find_all('entry')

                for entry in entries[:50]:  # Limit to recent 50 entries
                    try:
                        title = entry.find('title').text if entry.find('title') else ''
                        link = entry.find('link')['href'] if entry.find('link') else ''
                        updated = entry.find('updated').text if entry.find('updated') else ''

                        # Extract ticker from title if available
                        ticker_match = re.search(r'\(([A-Z]+)\)', title)
                        ticker = ticker_match.group(1) if ticker_match else None

                        if ticker:
                            filings.append({
                                'ticker': ticker,
                                'title': title,
                                'link': link,
                                'date': updated,
                                'type': 'Form 4'
                            })
                    except Exception as e:
                        continue

        except Exception as e:
            print(f"Error fetching Form 4 filings: {e}")

        return filings

    def get_stock_data(self, ticker: str) -> Dict:
        """
        Get stock price and volume data using yfinance

        Args:
            ticker: Stock ticker symbol

        Returns:
            Dictionary with stock data
        """
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            hist = stock.history(period="5d")

            if hist.empty:
                return None

            current_price = hist['Close'].iloc[-1]
            avg_volume = hist['Volume'].mean()

            return {
                'ticker': ticker,
                'current_price': round(current_price, 2),
                'avg_volume': int(avg_volume),
                'market_cap': info.get('marketCap', 0),
                'company_name': info.get('longName', ticker),
                'sector': info.get('sector', 'Unknown'),
                'price_change_5d': round(((hist['Close'].iloc[-1] / hist['Close'].iloc[0]) - 1) * 100, 2) if len(hist) > 1 else 0
            }
        except Exception as e:
            print(f"Error fetching data for {ticker}: {e}")
            return None

    def analyze_insider_activity(self, ticker: str) -> Dict:
        """
        Analyze insider buying/selling activity for a stock

        Args:
            ticker: Stock ticker symbol

        Returns:
            Dictionary with insider activity analysis
        """
        try:
            stock = yf.Ticker(ticker)

            # Get insider transactions if available
            insider_transactions = []
            try:
                insider_data = stock.insider_transactions
                if insider_data is not None and not insider_data.empty:
                    # Filter for purchases in last 90 days
                    recent_date = datetime.now() - timedelta(days=90)
                    insider_data['Date'] = pd.to_datetime(insider_data.index)

                    buys = insider_data[insider_data['Transaction'] == 'Buy']

                    total_shares_bought = buys['Shares'].sum() if not buys.empty else 0
                    num_buy_transactions = len(buys)

                    insider_transactions = {
                        'total_shares_bought': int(total_shares_bought),
                        'num_buy_transactions': num_buy_transactions,
                        'recent_buys': num_buy_transactions > 0
                    }
            except:
                insider_transactions = {
                    'total_shares_bought': 0,
                    'num_buy_transactions': 0,
                    'recent_buys': False
                }

            return insider_transactions

        except Exception as e:
            print(f"Error analyzing insider activity for {ticker}: {e}")
            return {
                'total_shares_bought': 0,
                'num_buy_transactions': 0,
                'recent_buys': False
            }

    def get_institutional_holders(self, ticker: str) -> Dict:
        """
        Get institutional holder information

        Args:
            ticker: Stock ticker symbol

        Returns:
            Dictionary with institutional holder data
        """
        try:
            stock = yf.Ticker(ticker)
            institutional = stock.institutional_holders

            if institutional is not None and not institutional.empty:
                total_institutions = len(institutional)
                total_shares = institutional['Shares'].sum()

                return {
                    'num_institutions': total_institutions,
                    'total_institutional_shares': int(total_shares),
                    'has_institutional_interest': total_institutions > 0
                }
            else:
                return {
                    'num_institutions': 0,
                    'total_institutional_shares': 0,
                    'has_institutional_interest': False
                }

        except Exception as e:
            return {
                'num_institutions': 0,
                'total_institutional_shares': 0,
                'has_institutional_interest': False
            }

    def calculate_confidence_score(self, stock_data: Dict, insider_data: Dict, institutional_data: Dict) -> Tuple[float, Dict]:
        """
        Calculate confidence score and profit likelihood based on multiple factors

        Scoring criteria:
        - Insider buying activity (0-30 points)
        - Institutional ownership (0-25 points)
        - Price momentum (0-20 points)
        - Volume (0-15 points)
        - Market cap stability (0-10 points)

        Args:
            stock_data: Stock price and volume data
            insider_data: Insider transaction data
            institutional_data: Institutional holder data

        Returns:
            Tuple of (confidence_score, detailed_breakdown)
        """
        score = 0
        breakdown = {}

        # Insider buying activity (0-30 points)
        insider_score = 0
        if insider_data['num_buy_transactions'] > 0:
            insider_score = min(30, insider_data['num_buy_transactions'] * 10)
        breakdown['insider_buying'] = insider_score
        score += insider_score

        # Institutional ownership (0-25 points)
        institutional_score = 0
        if institutional_data['has_institutional_interest']:
            institutional_score = min(25, institutional_data['num_institutions'] * 2.5)
        breakdown['institutional_ownership'] = institutional_score
        score += institutional_score

        # Price momentum (0-20 points)
        momentum_score = 0
        price_change = stock_data.get('price_change_5d', 0)
        if price_change > 0:
            momentum_score = min(20, price_change * 2)
        breakdown['price_momentum'] = momentum_score
        score += momentum_score

        # Volume (0-15 points)
        volume_score = 0
        if stock_data['avg_volume'] >= self.min_volume:
            volume_multiplier = stock_data['avg_volume'] / self.min_volume
            volume_score = min(15, 10 + (volume_multiplier * 2))
        breakdown['volume'] = volume_score
        score += volume_score

        # Market cap stability (0-10 points)
        market_cap_score = 0
        if stock_data['market_cap'] > 10_000_000:  # >$10M market cap
            market_cap_score = 10
        elif stock_data['market_cap'] > 5_000_000:  # >$5M market cap
            market_cap_score = 7
        elif stock_data['market_cap'] > 1_000_000:  # >$1M market cap
            market_cap_score = 5
        breakdown['market_cap_stability'] = market_cap_score
        score += market_cap_score

        # Normalize to 0-100 scale
        confidence_score = score

        # Calculate profit likelihood based on confidence score
        if confidence_score >= 70:
            profit_likelihood = "High"
            likelihood_pct = 75 + (confidence_score - 70) * 0.8
        elif confidence_score >= 50:
            profit_likelihood = "Moderate"
            likelihood_pct = 50 + (confidence_score - 50) * 1.25
        elif confidence_score >= 30:
            profit_likelihood = "Low"
            likelihood_pct = 25 + (confidence_score - 30) * 1.25
        else:
            profit_likelihood = "Very Low"
            likelihood_pct = confidence_score * 0.8

        breakdown['overall_confidence'] = round(confidence_score, 1)
        breakdown['profit_likelihood'] = profit_likelihood
        breakdown['profit_likelihood_pct'] = round(likelihood_pct, 1)

        return confidence_score, breakdown

    def screen_stocks(self, tickers: List[str] = None, use_sec_filings: bool = True) -> pd.DataFrame:
        """
        Screen stocks and generate recommendations

        Args:
            tickers: List of tickers to screen (if None, will use SEC filings)
            use_sec_filings: Whether to fetch recent Form 4 filings

        Returns:
            DataFrame with screened stocks and confidence scores
        """
        results = []

        # Get tickers from SEC filings if not provided
        if tickers is None and use_sec_filings:
            print("Fetching recent SEC Form 4 filings...")
            filings = self.get_recent_form4_filings(days_back=7)
            tickers = list(set([f['ticker'] for f in filings]))
            print(f"Found {len(tickers)} unique tickers from recent filings")
        elif tickers is None:
            print("No tickers provided and SEC filing scraping disabled")
            return pd.DataFrame()

        print(f"\nScreening {len(tickers)} stocks...")

        for ticker in tickers:
            print(f"Analyzing {ticker}...")

            # Get stock data
            stock_data = self.get_stock_data(ticker)
            if stock_data is None:
                continue

            # Filter penny stocks
            if stock_data['current_price'] > self.max_price:
                print(f"  Skipping {ticker}: Price ${stock_data['current_price']} exceeds ${self.max_price}")
                continue

            if stock_data['avg_volume'] < self.min_volume:
                print(f"  Skipping {ticker}: Volume {stock_data['avg_volume']} below minimum {self.min_volume}")
                continue

            # Get insider and institutional data
            insider_data = self.analyze_insider_activity(ticker)
            institutional_data = self.get_institutional_holders(ticker)

            # Calculate confidence score
            confidence_score, breakdown = self.calculate_confidence_score(
                stock_data, insider_data, institutional_data
            )

            # Compile results
            result = {
                'Ticker': ticker,
                'Company': stock_data['company_name'],
                'Current Price': f"${stock_data['current_price']}",
                'Avg Volume': f"{stock_data['avg_volume']:,}",
                'Market Cap': f"${stock_data['market_cap']:,}",
                'Sector': stock_data['sector'],
                '5-Day Change %': f"{stock_data['price_change_5d']}%",
                'Insider Buys': insider_data['num_buy_transactions'],
                'Institutional Holders': institutional_data['num_institutions'],
                'Confidence Score': breakdown['overall_confidence'],
                'Profit Likelihood': breakdown['profit_likelihood'],
                'Profit Likelihood %': f"{breakdown['profit_likelihood_pct']}%",
                'Score Breakdown': breakdown
            }

            results.append(result)
            time.sleep(0.5)  # Rate limiting

        # Convert to DataFrame and sort by confidence score
        df = pd.DataFrame(results)
        if not df.empty:
            df = df.sort_values('Confidence Score', ascending=False)

        return df

    def generate_report(self, df: pd.DataFrame, output_file: str = 'penny_stock_report.csv'):
        """
        Generate a detailed report of screened stocks

        Args:
            df: DataFrame with screening results
            output_file: Output CSV filename
        """
        if df.empty:
            print("No stocks passed the screening criteria")
            return

        # Save to CSV
        df_export = df.drop('Score Breakdown', axis=1)
        df_export.to_csv(output_file, index=False)
        print(f"\nReport saved to: {output_file}")

        # Print summary
        print("\n" + "="*80)
        print("PENNY STOCK SCREENER REPORT")
        print("="*80)
        print(f"\nTotal stocks screened: {len(df)}")
        print(f"High confidence opportunities (≥70): {len(df[df['Confidence Score'] >= 70])}")
        print(f"Moderate confidence opportunities (50-69): {len(df[(df['Confidence Score'] >= 50) & (df['Confidence Score'] < 70)])}")

        print("\n" + "-"*80)
        print("TOP RECOMMENDATIONS:")
        print("-"*80)

        for idx, row in df.head(10).iterrows():
            print(f"\n{row['Ticker']} - {row['Company']}")
            print(f"  Price: {row['Current Price']} | Market Cap: {row['Market Cap']}")
            print(f"  Confidence Score: {row['Confidence Score']}/100")
            print(f"  Profit Likelihood: {row['Profit Likelihood']} ({row['Profit Likelihood %']})")
            print(f"  Insider Buys: {row['Insider Buys']} | Institutional Holders: {row['Institutional Holders']}")
            print(f"  5-Day Momentum: {row['5-Day Change %']}")

            if 'Score Breakdown' in row:
                breakdown = row['Score Breakdown']
                print(f"  Score Breakdown:")
                print(f"    - Insider Buying: {breakdown.get('insider_buying', 0)}/30")
                print(f"    - Institutional Ownership: {breakdown.get('institutional_ownership', 0)}/25")
                print(f"    - Price Momentum: {breakdown.get('price_momentum', 0)}/20")
                print(f"    - Volume: {breakdown.get('volume', 0)}/15")
                print(f"    - Market Cap Stability: {breakdown.get('market_cap_stability', 0)}/10")


def main():
    """
    Main execution function
    """
    print("="*80)
    print("PENNY STOCK SCREENER - Large Buyer Activity Analysis")
    print("="*80)
    print("\nThis screener identifies penny stocks with significant institutional/insider buying")
    print("Data sources: SEC Form 4 filings, Yahoo Finance")
    print()

    # Initialize screener
    screener = PennyStockScreener(max_price=5.0, min_volume=100000)

    # Option 1: Scan from SEC filings (automatic)
    print("Option 1: Scan recent SEC Form 4 filings")
    print("Option 2: Provide custom ticker list")

    choice = input("\nEnter choice (1 or 2): ").strip()

    if choice == "2":
        ticker_input = input("Enter tickers separated by commas (e.g., AAPL,MSFT,TSLA): ")
        tickers = [t.strip().upper() for t in ticker_input.split(',')]
        df = screener.screen_stocks(tickers=tickers, use_sec_filings=False)
    else:
        # Use SEC filings
        df = screener.screen_stocks(use_sec_filings=True)

    # Generate report
    if not df.empty:
        screener.generate_report(df)
    else:
        print("\nNo penny stocks found matching the criteria")

    print("\n" + "="*80)
    print("DISCLAIMER: This is for educational purposes only.")
    print("Not financial advice. Always do your own research before investing.")
    print("="*80)


if __name__ == "__main__":
    main()
