# Quick Start Guide - F1 Race Winner Predictor

Get started with F1 race predictions in 3 simple steps!

## Step 1: Install Dependencies

```bash
cd F1_Predictor
pip install -r requirements.txt
```

## Step 2: Run Your First Prediction

```bash
python predict_race_winner.py
```

That's it! The system will:
1. Scrape current F1 data from the web
2. Analyze driver and team performance
3. Generate predictions for the next race

## Step 3: Explore Options

Try these commands:

```bash
# See detailed breakdown
python predict_race_winner.py --detailed

# Show top 10 predictions
python predict_race_winner.py --top 10

# Show current standings
python predict_race_winner.py --show-standings

# Show team news
python predict_race_winner.py --show-news

# Export results to CSV
python predict_race_winner.py --export my_predictions.csv
```

## Example Output

```
╔═══════════════════════════════════════════════════════╗
║     F1 RACE WINNER PREDICTION SYSTEM                  ║
╚═══════════════════════════════════════════════════════╝

⚙ Fetching latest F1 data...
✓ Data collection complete!

============================================================
TOP 5 PREDICTED WINNERS
============================================================

#1 - Max Verstappen
    Team:           Red Bull Racing
    Win Probability: 28.45%
    [██████████████                                      ]

🏆 PREDICTED WINNER: Max Verstappen (28.45%)
```

## Programmatic Usage

Use in your Python code:

```python
from f1_scraper import F1DataScraper
from feature_engineering import F1FeatureEngineer
from prediction_model import F1PredictionModel

# Quick prediction
scraper = F1DataScraper()
engineer = F1FeatureEngineer()
model = F1PredictionModel()

data = scraper.get_all_data()
features = engineer.engineer_features(data)
predictions = model.predict_winner(features)

print(f"Winner: {predictions['top_prediction']}")
```

## Next Steps

- Check out `example_usage.py` for more advanced examples
- Read the full `README.md` for detailed documentation
- Experiment with different circuit predictions
- Export and analyze prediction data

## Troubleshooting

**Issue**: Module not found errors
**Solution**: Make sure you're in the F1_Predictor directory and have installed requirements

**Issue**: Web scraping fails
**Solution**: The system uses fallback sample data. Check your internet connection.

**Issue**: Dependencies installation fails
**Solution**: Upgrade pip: `pip install --upgrade pip` then retry

---

Happy Predicting! 🏎️🏁
