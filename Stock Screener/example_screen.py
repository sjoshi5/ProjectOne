"""
Simple example script demonstrating the Penny Stock Screener
"""

from penny_stock_screener import PennyStockScreener
import pandas as pd


def example_with_popular_penny_stocks():
    """
    Example screening some popular penny stocks
    """
    print("="*80)
    print("EXAMPLE: Screening Popular Penny Stocks")
    print("="*80)

    # List of example penny stock tickers
    # Note: These are examples and their prices may vary over time
    example_tickers = [
        'SNDL',  # Sundial Growers
        'GNUS',  # Genius Brands
        'ZCMD',  # Zhongchao Inc
        'CTRM',  # Castor Maritime
        'NAKD',  # Naked Brand Group (if still trading)
        'SIRI',  # Sirius XM
        'TLRY',  # Tilray Brands
        'PLUG',  # Plug Power (may be above $5)
        'NOK',   # Nokia
        'AMC',   # AMC Entertainment (may be above $5)
    ]

    # Initialize screener with custom parameters
    screener = PennyStockScreener(
        max_price=5.0,      # Only stocks under $5
        min_volume=100000   # Minimum 100k daily volume for liquidity
    )

    print(f"\nScreening {len(example_tickers)} potential penny stocks...")
    print("This may take 1-2 minutes...\n")

    # Screen the stocks
    results = screener.screen_stocks(
        tickers=example_tickers,
        use_sec_filings=False  # Use our custom list instead of SEC filings
    )

    # Generate and save report
    if not results.empty:
        screener.generate_report(results, output_file='example_penny_stocks.csv')
        print(f"\n✓ Found {len(results)} qualifying penny stocks")
        print("✓ Full report saved to: example_penny_stocks.csv")
    else:
        print("\n✗ No stocks matched the penny stock criteria")
        print("  (They may be priced above $5 or have insufficient volume)")

    return results


def example_from_sec_filings():
    """
    Example screening from recent SEC Form 4 filings
    """
    print("\n" + "="*80)
    print("EXAMPLE: Screening from Recent SEC Form 4 Filings")
    print("="*80)

    # Initialize screener
    screener = PennyStockScreener(max_price=5.0, min_volume=50000)

    print("\nFetching recent insider trading activity from SEC...")
    print("This may take 2-3 minutes...\n")

    # Screen stocks from SEC filings
    results = screener.screen_stocks(use_sec_filings=True)

    # Generate report
    if not results.empty:
        screener.generate_report(results, output_file='sec_filing_penny_stocks.csv')
        print(f"\n✓ Found {len(results)} penny stocks with recent insider activity")
        print("✓ Full report saved to: sec_filing_penny_stocks.csv")
    else:
        print("\n✗ No penny stocks found in recent SEC filings")

    return results


def quick_analysis_single_stock(ticker: str):
    """
    Quick analysis of a single stock

    Args:
        ticker: Stock ticker to analyze
    """
    print("\n" + "="*80)
    print(f"QUICK ANALYSIS: {ticker}")
    print("="*80)

    screener = PennyStockScreener(max_price=10.0, min_volume=10000)

    results = screener.screen_stocks(tickers=[ticker], use_sec_filings=False)

    if not results.empty:
        stock = results.iloc[0]
        print(f"\n{stock['Company']}")
        print(f"Price: {stock['Current Price']}")
        print(f"Confidence Score: {stock['Confidence Score']}/100")
        print(f"Profit Likelihood: {stock['Profit Likelihood']} ({stock['Profit Likelihood %']})")
        print(f"\nInsider Buys: {stock['Insider Buys']}")
        print(f"Institutional Holders: {stock['Institutional Holders']}")
        print(f"5-Day Price Change: {stock['5-Day Change %']}")

        if 'Score Breakdown' in stock:
            breakdown = stock['Score Breakdown']
            print(f"\nDetailed Score Breakdown:")
            print(f"  Insider Buying: {breakdown['insider_buying']}/30")
            print(f"  Institutional Ownership: {breakdown['institutional_ownership']}/25")
            print(f"  Price Momentum: {breakdown['price_momentum']}/20")
            print(f"  Volume: {breakdown['volume']}/15")
            print(f"  Market Cap Stability: {breakdown['market_cap_stability']}/10")
    else:
        print(f"\nCould not analyze {ticker} - may not meet criteria or data unavailable")


def main():
    """
    Main example runner
    """
    print("\n" + "="*80)
    print("PENNY STOCK SCREENER - EXAMPLES")
    print("="*80)
    print("\nChoose an example to run:\n")
    print("1. Screen a list of popular penny stocks")
    print("2. Screen from recent SEC Form 4 filings (insider trading)")
    print("3. Quick analysis of a single stock")
    print("4. Run all examples")

    choice = input("\nEnter your choice (1-4): ").strip()

    if choice == "1":
        example_with_popular_penny_stocks()
    elif choice == "2":
        example_from_sec_filings()
    elif choice == "3":
        ticker = input("Enter stock ticker: ").strip().upper()
        quick_analysis_single_stock(ticker)
    elif choice == "4":
        example_with_popular_penny_stocks()
        print("\n" + "="*80 + "\n")
        example_from_sec_filings()
    else:
        print("Invalid choice. Running default example...")
        example_with_popular_penny_stocks()

    print("\n" + "="*80)
    print("DISCLAIMER: For educational purposes only. Not financial advice.")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
