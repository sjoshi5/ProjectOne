"""
F1 Race Winner Predictor
A machine learning system for predicting Formula 1 race winners using web scraping.
"""

from .f1_scraper import F1DataScraper
from .feature_engineering import F1FeatureEngineer
from .prediction_model import F1PredictionModel, EnsembleF1Predictor

__version__ = "1.0.0"
__all__ = [
    'F1DataScraper',
    'F1FeatureEngineer',
    'F1PredictionModel',
    'EnsembleF1Predictor'
]
