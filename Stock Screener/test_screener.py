"""
Simple test script to verify the screener is working correctly
"""

from penny_stock_screener import PennyStockScreener
import sys


def test_initialization():
    """Test that the screener initializes correctly"""
    print("Testing screener initialization...")
    try:
        screener = PennyStockScreener(max_price=5.0, min_volume=100000)
        print("✓ Screener initialized successfully")
        return True
    except Exception as e:
        print(f"✗ Initialization failed: {e}")
        return False


def test_stock_data_fetch():
    """Test fetching data for a known stock"""
    print("\nTesting stock data fetch...")
    try:
        screener = PennyStockScreener()

        # Test with a well-known stock (AAPL might be above penny stock price, but should have data)
        test_ticker = "AAPL"
        print(f"Fetching data for {test_ticker}...")

        stock_data = screener.get_stock_data(test_ticker)

        if stock_data and 'current_price' in stock_data:
            print(f"✓ Successfully fetched data for {test_ticker}")
            print(f"  Price: ${stock_data['current_price']}")
            print(f"  Volume: {stock_data['avg_volume']:,}")
            return True
        else:
            print(f"✗ No data returned for {test_ticker}")
            return False
    except Exception as e:
        print(f"✗ Data fetch failed: {e}")
        return False


def test_confidence_scoring():
    """Test confidence score calculation"""
    print("\nTesting confidence scoring...")
    try:
        screener = PennyStockScreener()

        # Mock data for testing
        stock_data = {
            'current_price': 2.50,
            'avg_volume': 500000,
            'market_cap': 50_000_000,
            'price_change_5d': 5.0
        }

        insider_data = {
            'num_buy_transactions': 2,
            'total_shares_bought': 10000,
            'recent_buys': True
        }

        institutional_data = {
            'num_institutions': 10,
            'total_institutional_shares': 1_000_000,
            'has_institutional_interest': True
        }

        confidence_score, breakdown = screener.calculate_confidence_score(
            stock_data, insider_data, institutional_data
        )

        print(f"✓ Confidence score calculated: {confidence_score}/100")
        print(f"  Profit Likelihood: {breakdown['profit_likelihood']}")
        print(f"  Score Breakdown: {breakdown}")
        return True

    except Exception as e:
        print(f"✗ Confidence scoring failed: {e}")
        return False


def test_penny_stock_screen():
    """Test screening a single known penny stock"""
    print("\nTesting penny stock screening...")
    try:
        screener = PennyStockScreener(max_price=10.0, min_volume=10000)

        # Test with a stock that's typically low-priced
        test_tickers = ['SIRI']  # Sirius XM is often under $10
        print(f"Screening {test_tickers}...")

        results = screener.screen_stocks(tickers=test_tickers, use_sec_filings=False)

        if results is not None:
            print(f"✓ Screening completed")
            if not results.empty:
                print(f"  Found {len(results)} qualifying stock(s)")
                print(f"  Columns: {list(results.columns)}")
            else:
                print(f"  No stocks qualified (may be above price threshold)")
            return True
        else:
            print(f"✗ Screening returned None")
            return False

    except Exception as e:
        print(f"✗ Screening failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """Run all tests"""
    print("="*80)
    print("PENNY STOCK SCREENER - TEST SUITE")
    print("="*80)

    tests = [
        ("Initialization", test_initialization),
        ("Stock Data Fetch", test_stock_data_fetch),
        ("Confidence Scoring", test_confidence_scoring),
        ("Penny Stock Screen", test_penny_stock_screen),
    ]

    results = []
    for test_name, test_func in tests:
        print(f"\n{'-'*80}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"✗ Test '{test_name}' crashed: {e}")
            results.append((test_name, False))

    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{test_name}: {status}")

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 All tests passed!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
        return 1


if __name__ == "__main__":
    exit_code = run_all_tests()
    sys.exit(exit_code)
