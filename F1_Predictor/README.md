# 🏎️ F1 Race Winner Predictor

A Python-based machine learning system that predicts Formula 1 race winners using real-time web scraping and advanced analytics.

## 🎯 Features

- **Real-time Data Scraping**: Automatically fetches current F1 standings, race results, and team news
- **Advanced Feature Engineering**: Analyzes driver form, momentum, team strength, and circuit characteristics
- **Machine Learning Models**: Uses Random Forest and Gradient Boosting for accurate predictions
- **Circuit-Specific Analysis**: Accounts for different circuit types and team strengths
- **Team News Integration**: Incorporates recent team developments and upgrades
- **Comprehensive Reporting**: Detailed predictions with probability scores and insights

## 📋 Requirements

- Python 3.8 or higher
- Internet connection (for web scraping)

## 🚀 Installation

1. **Clone the repository** (if not already done):
```bash
cd F1_Predictor
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

## 💻 Usage

### Basic Prediction

Run a basic prediction for the next race:

```bash
python predict_race_winner.py
```

### Advanced Options

**Show top 10 predictions with detailed breakdown:**
```bash
python predict_race_winner.py --top 10 --detailed
```

**Show current driver standings:**
```bash
python predict_race_winner.py --show-standings
```

**Show recent team news:**
```bash
python predict_race_winner.py --show-news
```

**Predict for a specific circuit:**
```bash
python predict_race_winner.py --circuit Monaco
python predict_race_winner.py --circuit Monza
python predict_race_winner.py --circuit Singapore
```

**Export predictions to CSV:**
```bash
python predict_race_winner.py --export predictions.csv
```

**Combine multiple options:**
```bash
python predict_race_winner.py --detailed --show-standings --show-news --export results.csv
```

## 🏗️ Architecture

### Components

1. **f1_scraper.py**: Web scraping module
   - Fetches driver and constructor standings
   - Retrieves recent race results
   - Gets next race information
   - Scrapes team news and developments

2. **feature_engineering.py**: Data processing module
   - Calculates driver form and momentum
   - Evaluates team strength
   - Applies circuit-specific modifiers
   - Integrates team news impact

3. **prediction_model.py**: Machine learning module
   - Random Forest classifier
   - Gradient Boosting classifier
   - Ensemble prediction system
   - Model training and evaluation

4. **predict_race_winner.py**: Main prediction script
   - User-friendly CLI interface
   - Formatted output and visualizations
   - Export capabilities

### Prediction Factors

The system considers multiple factors:

- **Championship Position** (30%): Current standings
- **Recent Form** (30%): Performance in last 5 races
- **Team Strength** (20%): Constructor championship position
- **Momentum** (20%): Improving/declining performance trend
- **Circuit Type**: Street vs High-Speed vs Mixed circuits
- **Team News**: Recent upgrades and developments

## 📊 Example Output

```
╔═══════════════════════════════════════════════════════╗
║     F1 RACE WINNER PREDICTION SYSTEM                  ║
║     Powered by Web Scraping & Machine Learning        ║
╚═══════════════════════════════════════════════════════╝

============================================================
NEXT RACE INFORMATION
============================================================
Race:     Abu Dhabi Grand Prix
Circuit:  Yas Marina
Location: United Arab Emirates
Date:     2024-12-08
============================================================

============================================================
TOP 5 PREDICTED WINNERS
============================================================

#1 - Max Verstappen
    Team:           Red Bull Racing
    Win Probability: 28.45%
    [██████████████                                      ]

#2 - Lando Norris
    Team:           McLaren
    Win Probability: 23.12%
    [███████████                                         ]

...

🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆
   PREDICTED WINNER: Max Verstappen
   Confidence: 28.45%
🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆🏆
```

## 🔧 Programmatic Usage

Use the predictor in your own Python code:

```python
from f1_scraper import F1DataScraper
from feature_engineering import F1FeatureEngineer
from prediction_model import F1PredictionModel

# Scrape data
scraper = F1DataScraper()
data = scraper.get_all_data()

# Engineer features
engineer = F1FeatureEngineer()
features = engineer.engineer_features(data)

# Make prediction
model = F1PredictionModel()
predictions = model.predict_winner(features)

print(f"Winner: {predictions['top_prediction']}")
print(f"Confidence: {predictions['confidence']:.2f}%")
```

## 📈 Training Custom Models

Train a custom model with historical data:

```python
from prediction_model import F1PredictionModel
import pandas as pd

# Load historical race data (you need to provide this)
historical_data = pd.read_csv('historical_races.csv')

# Train model
model = F1PredictionModel('random_forest')
model.train_model(historical_data, target_column='winner')

# Save model
model.save_model('my_f1_model.pkl')

# Load later
model.load_model('my_f1_model.pkl')
```

## 🌐 Data Sources

The system scrapes data from public Formula 1 websites. If web scraping fails, it uses sample data as fallback to demonstrate functionality.

**Note**: This tool is for educational and entertainment purposes. Always respect website terms of service when scraping.

## ⚠️ Limitations

- Predictions are probabilistic and don't account for:
  - Race-day weather conditions
  - Mechanical failures
  - Accidents and safety cars
  - Strategic decisions
  - Starting grid positions (qualifying)

- Web scraping may fail if websites change their structure
- Real-time accuracy depends on data freshness

## 🔮 Future Enhancements

- [ ] Weather forecast integration
- [ ] Qualifying results analysis
- [ ] Pit stop strategy modeling
- [ ] Driver vs driver head-to-head analysis
- [ ] Historical circuit performance data
- [ ] Real-time race prediction updates
- [ ] API endpoint for predictions
- [ ] Web dashboard interface

## 📝 License

This project is for educational purposes. Please ensure compliance with data source terms of service.

## 🤝 Contributing

Contributions are welcome! Areas for improvement:
- Enhanced scraping for more data sources
- Additional ML models and ensembles
- Better feature engineering
- Historical data integration
- Visualization improvements

## 📧 Support

For issues or questions, please create an issue in the repository.

---

**Disclaimer**: This tool provides predictions based on statistical analysis and machine learning. F1 races involve many unpredictable factors. Use predictions for entertainment purposes only.
