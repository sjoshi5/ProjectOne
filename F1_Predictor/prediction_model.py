"""
F1 Race Winner Prediction Model
Machine learning model for predicting Formula 1 race winners.
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split, cross_val_score
import pickle
import os


class F1PredictionModel:
    """
    Machine Learning model for F1 race winner prediction.
    Uses ensemble methods for robust predictions.
    """

    def __init__(self, model_type='random_forest'):
        self.model_type = model_type
        self.model = None
        self.label_encoder = LabelEncoder()
        self.scaler = StandardScaler()
        self.feature_columns = [
            'current_points',
            'championship_position',
            'position_score',
            'recent_form',
            'momentum',
            'team_strength'
        ]
        self.is_fitted = False

    def prepare_training_data(self, features_df, target_column='driver'):
        """
        Prepare features for model training.

        Args:
            features_df: DataFrame with engineered features
            target_column: Column containing the target variable (winner)

        Returns:
            X: Feature matrix
            y: Target vector
        """
        # Select feature columns that exist in the dataframe
        available_features = [col for col in self.feature_columns if col in features_df.columns]

        X = features_df[available_features].copy()
        y = features_df[target_column].copy()

        # Handle missing values
        X = X.fillna(X.mean())

        return X, y

    def train_model(self, features_df, target_column='driver'):
        """
        Train the prediction model on historical data.

        Args:
            features_df: DataFrame with engineered features and outcomes
            target_column: Column containing the race winner

        Returns:
            dict: Training metrics
        """
        print(f"Training {self.model_type} model...")

        # Prepare data
        X, y = self.prepare_training_data(features_df, target_column)

        # Encode target labels
        y_encoded = self.label_encoder.fit_transform(y)

        # Scale features
        X_scaled = self.scaler.fit_transform(X)

        # Initialize model
        if self.model_type == 'random_forest':
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                min_samples_split=5,
                random_state=42,
                class_weight='balanced'
            )
        elif self.model_type == 'gradient_boosting':
            self.model = GradientBoostingClassifier(
                n_estimators=100,
                max_depth=5,
                learning_rate=0.1,
                random_state=42
            )
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")

        # Train model
        self.model.fit(X_scaled, y_encoded)
        self.is_fitted = True

        # Calculate training metrics
        train_score = self.model.score(X_scaled, y_encoded)

        # Cross-validation score
        cv_scores = cross_val_score(self.model, X_scaled, y_encoded, cv=3)

        metrics = {
            'train_accuracy': train_score,
            'cv_mean_accuracy': cv_scores.mean(),
            'cv_std_accuracy': cv_scores.std()
        }

        print(f"Training complete! Train accuracy: {train_score:.3f}")
        print(f"Cross-validation accuracy: {cv_scores.mean():.3f} (+/- {cv_scores.std():.3f})")

        return metrics

    def predict_winner(self, features_df):
        """
        Predict race winner from current features.

        Args:
            features_df: DataFrame with engineered features

        Returns:
            dict: Prediction results with probabilities
        """
        if not self.is_fitted:
            # If model not trained, use rule-based prediction
            return self._rule_based_prediction(features_df)

        # Prepare features
        X, _ = self.prepare_training_data(features_df)
        X_scaled = self.scaler.transform(X)

        # Get predictions and probabilities
        predictions = self.model.predict(X_scaled)
        probabilities = self.model.predict_proba(X_scaled)

        # Convert predictions back to driver names
        predicted_drivers = self.label_encoder.inverse_transform(predictions)

        # Create results DataFrame
        results = pd.DataFrame({
            'driver': features_df['driver'].values,
            'team': features_df['team'].values,
            'predicted_winner': predicted_drivers,
        })

        # Add probability for predicted class
        for i, driver_probs in enumerate(probabilities):
            max_prob_idx = np.argmax(driver_probs)
            results.loc[i, 'win_probability'] = driver_probs[max_prob_idx] * 100

        # Sort by probability
        results = results.sort_values('win_probability', ascending=False)

        return {
            'predictions': results,
            'top_prediction': results.iloc[0]['driver'],
            'confidence': results.iloc[0]['win_probability']
        }

    def _rule_based_prediction(self, features_df):
        """
        Rule-based prediction when ML model is not trained.
        Uses feature engineering scores.
        """
        print("Using rule-based prediction (model not trained)")

        # Sort by prediction score
        sorted_df = features_df.sort_values('prediction_score', ascending=False).copy()

        # Calculate win probabilities based on prediction scores
        total_score = sorted_df['prediction_score'].sum()
        if total_score > 0:
            sorted_df['win_probability'] = (
                sorted_df['prediction_score'] / total_score * 100
            )
        else:
            sorted_df['win_probability'] = 100 / len(sorted_df)

        results = sorted_df[['driver', 'team', 'win_probability']].copy()

        return {
            'predictions': results,
            'top_prediction': results.iloc[0]['driver'],
            'confidence': results.iloc[0]['win_probability']
        }

    def get_feature_importance(self):
        """
        Get feature importance from trained model.

        Returns:
            DataFrame: Features sorted by importance
        """
        if not self.is_fitted or self.model is None:
            print("Model not trained yet")
            return None

        if hasattr(self.model, 'feature_importances_'):
            importance_df = pd.DataFrame({
                'feature': self.feature_columns,
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)

            return importance_df

        return None

    def save_model(self, filepath='f1_model.pkl'):
        """
        Save trained model to disk.
        """
        if not self.is_fitted:
            print("Model not trained yet")
            return

        model_data = {
            'model': self.model,
            'label_encoder': self.label_encoder,
            'scaler': self.scaler,
            'feature_columns': self.feature_columns,
            'model_type': self.model_type
        }

        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)

        print(f"Model saved to {filepath}")

    def load_model(self, filepath='f1_model.pkl'):
        """
        Load trained model from disk.
        """
        if not os.path.exists(filepath):
            print(f"Model file not found: {filepath}")
            return False

        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)

        self.model = model_data['model']
        self.label_encoder = model_data['label_encoder']
        self.scaler = model_data['scaler']
        self.feature_columns = model_data['feature_columns']
        self.model_type = model_data['model_type']
        self.is_fitted = True

        print(f"Model loaded from {filepath}")
        return True


class EnsembleF1Predictor:
    """
    Ensemble predictor combining multiple models for better accuracy.
    """

    def __init__(self):
        self.models = [
            F1PredictionModel('random_forest'),
            F1PredictionModel('gradient_boosting')
        ]
        self.weights = [0.6, 0.4]  # Weights for each model

    def train_ensemble(self, features_df):
        """
        Train all models in the ensemble.
        """
        print("Training ensemble models...")

        for i, model in enumerate(self.models):
            print(f"\nTraining model {i+1}/{len(self.models)}...")
            model.train_model(features_df)

        print("\nEnsemble training complete!")

    def predict_winner(self, features_df):
        """
        Predict using ensemble voting.
        """
        # Get predictions from all models
        all_predictions = []

        for model in self.models:
            pred = model.predict_winner(features_df)
            all_predictions.append(pred['predictions'])

        # Combine predictions with weighted voting
        drivers = features_df['driver'].unique()
        combined_scores = {}

        for driver in drivers:
            score = 0
            for i, preds in enumerate(all_predictions):
                driver_pred = preds[preds['driver'] == driver]
                if not driver_pred.empty:
                    score += driver_pred.iloc[0]['win_probability'] * self.weights[i]

            combined_scores[driver] = score

        # Create final results
        results_df = pd.DataFrame([
            {
                'driver': driver,
                'team': features_df[features_df['driver'] == driver].iloc[0]['team'],
                'win_probability': score
            }
            for driver, score in combined_scores.items()
        ]).sort_values('win_probability', ascending=False)

        return {
            'predictions': results_df,
            'top_prediction': results_df.iloc[0]['driver'],
            'confidence': results_df.iloc[0]['win_probability']
        }


if __name__ == "__main__":
    from f1_scraper import F1DataScraper
    from feature_engineering import F1FeatureEngineer

    # Example usage
    scraper = F1DataScraper()
    raw_data = scraper.get_all_data()

    engineer = F1FeatureEngineer()
    features = engineer.engineer_features(raw_data)

    # Rule-based prediction (no training needed)
    model = F1PredictionModel()
    predictions = model.predict_winner(features)

    print("\n=== Race Winner Predictions ===")
    print(predictions['predictions'].head())
    print(f"\nTop prediction: {predictions['top_prediction']}")
    print(f"Confidence: {predictions['confidence']:.2f}%")
