#!/usr/bin/env python3
"""
F1 Race Winner Predictor - Main Script
Predicts the winner of the next Formula 1 race using web scraping and ML.

Usage:
    python predict_race_winner.py [options]

Options:
    --detailed      Show detailed prediction breakdown
    --top N         Show top N predictions (default: 5)
    --export FILE   Export predictions to CSV file
    --circuit NAME  Specify circuit for prediction
"""

import sys
import argparse
from datetime import datetime
from f1_scraper import F1DataScraper
from feature_engineering import F1FeatureEngineer
from prediction_model import F1PredictionModel


def print_banner():
    """Print application banner."""
    banner = """
    ╔═══════════════════════════════════════════════════════╗
    ║     F1 RACE WINNER PREDICTION SYSTEM                  ║
    ║     Powered by Web Scraping & Machine Learning        ║
    ╚═══════════════════════════════════════════════════════╝
    """
    print(banner)


def print_next_race_info(next_race):
    """Display information about the next race."""
    print("\n" + "="*60)
    print("NEXT RACE INFORMATION")
    print("="*60)
    print(f"Race:     {next_race['race_name']}")
    print(f"Circuit:  {next_race['circuit']}")
    print(f"Location: {next_race['country']}")
    print(f"Date:     {next_race['date']}")
    print("="*60)


def print_predictions(predictions_df, top_n=5, detailed=False):
    """
    Display prediction results in a formatted table.

    Args:
        predictions_df: DataFrame with predictions
        top_n: Number of top predictions to show
        detailed: Whether to show detailed breakdown
    """
    print("\n" + "="*60)
    print(f"TOP {top_n} PREDICTED WINNERS")
    print("="*60)

    for i, row in predictions_df.head(top_n).iterrows():
        rank = i + 1 if isinstance(i, int) else list(predictions_df.index).index(i) + 1

        print(f"\n#{rank} - {row['driver']}")
        print(f"    Team:           {row['team']}")
        print(f"    Win Probability: {row['win_probability']:.2f}%")

        if detailed and 'prediction_score' in row:
            print(f"    Overall Score:   {row['prediction_score']:.2f}")
            if 'recent_form' in row:
                print(f"    Recent Form:     {row['recent_form']:.2f}")
            if 'momentum' in row:
                print(f"    Momentum:        {row['momentum']:.2f}")
            if 'team_strength' in row:
                print(f"    Team Strength:   {row['team_strength']:.2f}")

        # Visual probability bar
        bar_length = int(row['win_probability'] / 2)  # Scale to 50 chars max
        bar = "█" * bar_length
        print(f"    [{bar:<50}]")

    print("\n" + "="*60)


def print_driver_standings(standings_df, top_n=10):
    """Display current driver championship standings."""
    print("\n" + "="*60)
    print("CURRENT DRIVER STANDINGS")
    print("="*60)
    print(f"{'Pos':<5} {'Driver':<20} {'Team':<20} {'Points':<10}")
    print("-"*60)

    for _, row in standings_df.head(top_n).iterrows():
        print(f"{row['position']:<5} {row['driver']:<20} {row['team']:<20} {row['points']:<10}")

    print("="*60)


def print_team_news(news_items):
    """Display recent team news and developments."""
    print("\n" + "="*60)
    print("RECENT TEAM NEWS & DEVELOPMENTS")
    print("="*60)

    for news in news_items[:5]:
        impact_icon = "↑" if news['impact'] == 'positive' else "↓" if news['impact'] == 'negative' else "→"
        print(f"\n{impact_icon} {news['team']}")
        print(f"  {news['headline']}")
        print(f"  Date: {news['date']}")

    print("\n" + "="*60)


def export_predictions(predictions_df, filepath):
    """Export predictions to CSV file."""
    try:
        predictions_df.to_csv(filepath, index=False)
        print(f"\n✓ Predictions exported to: {filepath}")
        return True
    except Exception as e:
        print(f"\n✗ Error exporting predictions: {e}")
        return False


def main():
    """Main execution function."""
    parser = argparse.ArgumentParser(
        description='Predict F1 race winner using web scraping and ML'
    )
    parser.add_argument(
        '--detailed',
        action='store_true',
        help='Show detailed prediction breakdown'
    )
    parser.add_argument(
        '--top',
        type=int,
        default=5,
        help='Number of top predictions to show (default: 5)'
    )
    parser.add_argument(
        '--export',
        type=str,
        help='Export predictions to CSV file'
    )
    parser.add_argument(
        '--circuit',
        type=str,
        help='Specify circuit name for prediction'
    )
    parser.add_argument(
        '--show-standings',
        action='store_true',
        help='Show current driver standings'
    )
    parser.add_argument(
        '--show-news',
        action='store_true',
        help='Show recent team news'
    )

    args = parser.parse_args()

    # Print banner
    print_banner()
    print(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    try:
        # Step 1: Scrape F1 data
        print("⚙ STEP 1: Fetching latest F1 data from web sources...")
        scraper = F1DataScraper()
        raw_data = scraper.get_all_data()
        print("✓ Data collection complete!\n")

        # Display next race info
        print_next_race_info(raw_data['next_race'])

        # Show standings if requested
        if args.show_standings:
            print_driver_standings(raw_data['driver_standings'])

        # Show team news if requested
        if args.show_news:
            print_team_news(raw_data['team_news'])

        # Update circuit info if specified
        if args.circuit:
            raw_data['circuit_info'] = scraper.get_circuit_info(args.circuit)
            print(f"\n⚙ Using circuit: {args.circuit}")

        # Step 2: Engineer features
        print("\n⚙ STEP 2: Engineering prediction features...")
        engineer = F1FeatureEngineer()
        features = engineer.engineer_features(raw_data)
        print("✓ Feature engineering complete!\n")

        # Step 3: Make predictions
        print("⚙ STEP 3: Running prediction model...")
        model = F1PredictionModel()
        predictions = model.predict_winner(features)
        print("✓ Predictions generated!\n")

        # Display predictions
        print_predictions(
            predictions['predictions'],
            top_n=args.top,
            detailed=args.detailed
        )

        # Highlight top prediction
        print("\n" + "🏆"*30)
        print(f"   PREDICTED WINNER: {predictions['top_prediction']}")
        print(f"   Confidence: {predictions['confidence']:.2f}%")
        print("🏆"*30 + "\n")

        # Export if requested
        if args.export:
            export_predictions(predictions['predictions'], args.export)

        # Additional insights
        print("\n📊 PREDICTION INSIGHTS")
        print("="*60)
        print("This prediction is based on:")
        print("  • Current championship standings")
        print("  • Recent race performance (last 5 races)")
        print("  • Team strength and constructor standings")
        print("  • Driver momentum and form")
        print("  • Circuit characteristics")
        print("  • Recent team developments and news")
        print("\nNote: Predictions are probabilistic and subject to")
        print("race-day variables (weather, incidents, strategy, etc.)")
        print("="*60 + "\n")

        return 0

    except KeyboardInterrupt:
        print("\n\n⚠ Prediction interrupted by user")
        return 1
    except Exception as e:
        print(f"\n✗ Error during prediction: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
