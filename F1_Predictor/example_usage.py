"""
Example Usage of F1 Race Winner Predictor
Demonstrates various ways to use the prediction system.
"""

from f1_scraper import F1DataScraper
from feature_engineering import F1FeatureEngineer
from prediction_model import F1PredictionModel, EnsembleF1Predictor


def example_basic_prediction():
    """Basic prediction example."""
    print("\n" + "="*60)
    print("EXAMPLE 1: Basic Prediction")
    print("="*60)

    # Initialize components
    scraper = F1DataScraper()
    engineer = F1FeatureEngineer()
    model = F1PredictionModel()

    # Get data and predict
    data = scraper.get_all_data()
    features = engineer.engineer_features(data)
    predictions = model.predict_winner(features)

    # Display results
    print(f"\nPredicted Winner: {predictions['top_prediction']}")
    print(f"Confidence: {predictions['confidence']:.2f}%")
    print("\nTop 3 Predictions:")
    for i, row in predictions['predictions'].head(3).iterrows():
        print(f"  {i+1}. {row['driver']} ({row['win_probability']:.2f}%)")


def example_detailed_analysis():
    """Detailed analysis with all features."""
    print("\n" + "="*60)
    print("EXAMPLE 2: Detailed Feature Analysis")
    print("="*60)

    scraper = F1DataScraper()
    engineer = F1FeatureEngineer()

    data = scraper.get_all_data()
    features = engineer.engineer_features(data)

    # Show features for top driver
    top_driver = features.iloc[0]
    print(f"\nDetailed Analysis for {top_driver['driver']}:")
    print(f"  Team: {top_driver['team']}")
    print(f"  Championship Position: {top_driver['championship_position']}")
    print(f"  Current Points: {top_driver['current_points']}")
    print(f"  Recent Form Score: {top_driver['recent_form']:.2f}")
    print(f"  Momentum: {top_driver['momentum']:.2f}")
    print(f"  Team Strength: {top_driver['team_strength']:.2f}")
    print(f"  Overall Prediction Score: {top_driver['prediction_score']:.2f}")


def example_circuit_comparison():
    """Compare predictions for different circuits."""
    print("\n" + "="*60)
    print("EXAMPLE 3: Circuit-Specific Predictions")
    print("="*60)

    scraper = F1DataScraper()
    engineer = F1FeatureEngineer()
    model = F1PredictionModel()

    circuits = ['Monaco', 'Monza', 'Silverstone']

    for circuit in circuits:
        print(f"\n--- {circuit} Circuit ---")

        # Get data with specific circuit
        data = scraper.get_all_data()
        data['circuit_info'] = scraper.get_circuit_info(circuit)

        # Predict
        features = engineer.engineer_features(data)
        predictions = model.predict_winner(features)

        # Show top 3
        print(f"Circuit Type: {data['circuit_info']['type']}")
        print("Top 3 Predictions:")
        for i, row in predictions['predictions'].head(3).iterrows():
            print(f"  {i+1}. {row['driver']} - {row['win_probability']:.2f}%")


def example_team_analysis():
    """Analyze team performance and strength."""
    print("\n" + "="*60)
    print("EXAMPLE 4: Team Performance Analysis")
    print("="*60)

    scraper = F1DataScraper()
    data = scraper.get_all_data()

    print("\nConstructor Standings:")
    print("-" * 60)
    for _, team in data['constructor_standings'].iterrows():
        print(f"{team['position']:>3}. {team['team']:<25} {team['points']:>6.0f} pts")

    print("\nRecent Team News:")
    print("-" * 60)
    for news in data['team_news']:
        print(f"{news['team']:<25} {news['headline']}")


def example_driver_form():
    """Analyze driver form from recent races."""
    print("\n" + "="*60)
    print("EXAMPLE 5: Driver Form Analysis")
    print("="*60)

    scraper = F1DataScraper()
    engineer = F1FeatureEngineer()

    data = scraper.get_all_data()

    print("\nRecent Race Winners:")
    print("-" * 60)
    for _, race in data['recent_results'].iterrows():
        print(f"{race['race']:<20} Winner: {race['winner']}")

    print("\n\nDriver Form Scores:")
    print("-" * 60)

    features = engineer.engineer_features(data)
    form_sorted = features.sort_values('recent_form', ascending=False)

    for _, driver in form_sorted.head(5).iterrows():
        print(f"{driver['driver']:<25} Form: {driver['recent_form']:>6.2f}")


def example_ensemble_prediction():
    """Use ensemble model for better predictions."""
    print("\n" + "="*60)
    print("EXAMPLE 6: Ensemble Model Prediction")
    print("="*60)

    scraper = F1DataScraper()
    engineer = F1FeatureEngineer()

    data = scraper.get_all_data()
    features = engineer.engineer_features(data)

    # Note: Ensemble needs training data, will use rule-based fallback
    print("\nUsing ensemble of Random Forest and Gradient Boosting")
    print("(Note: Using rule-based prediction without training data)")

    ensemble = EnsembleF1Predictor()
    predictions = ensemble.predict_winner(features)

    print(f"\nEnsemble Prediction: {predictions['top_prediction']}")
    print(f"Confidence: {predictions['confidence']:.2f}%")

    print("\nTop 5 Ensemble Predictions:")
    for i, row in predictions['predictions'].head(5).iterrows():
        print(f"  {i+1}. {row['driver']:<25} {row['win_probability']:>6.2f}%")


def example_export_data():
    """Export predictions and features to files."""
    print("\n" + "="*60)
    print("EXAMPLE 7: Export Predictions and Features")
    print("="*60)

    scraper = F1DataScraper()
    engineer = F1FeatureEngineer()
    model = F1PredictionModel()

    data = scraper.get_all_data()
    features = engineer.engineer_features(data)
    predictions = model.predict_winner(features)

    # Export predictions
    predictions['predictions'].to_csv('predictions_export.csv', index=False)
    print("\n✓ Predictions exported to: predictions_export.csv")

    # Export features
    engineer.export_features('features_export.csv')
    print("✓ Features exported to: features_export.csv")


def main():
    """Run all examples."""
    print("\n" + "="*60)
    print("F1 RACE WINNER PREDICTOR - USAGE EXAMPLES")
    print("="*60)

    examples = [
        ("Basic Prediction", example_basic_prediction),
        ("Detailed Analysis", example_detailed_analysis),
        ("Circuit Comparison", example_circuit_comparison),
        ("Team Analysis", example_team_analysis),
        ("Driver Form", example_driver_form),
        ("Ensemble Prediction", example_ensemble_prediction),
        ("Export Data", example_export_data),
    ]

    print("\nAvailable Examples:")
    for i, (name, _) in enumerate(examples, 1):
        print(f"  {i}. {name}")

    print("\nRunning Example 1 (Basic Prediction)...")
    example_basic_prediction()

    print("\n\nTo run other examples, uncomment the relevant function calls")
    print("in this script or run them individually.\n")

    # Uncomment to run more examples:
    # example_detailed_analysis()
    # example_circuit_comparison()
    # example_team_analysis()
    # example_driver_form()
    # example_ensemble_prediction()
    # example_export_data()


if __name__ == "__main__":
    main()
