"""
Feature Engineering for F1 Race Predictions
Processes scraped data and creates features for the prediction model.
"""

import pandas as pd
import numpy as np
from datetime import datetime


class F1FeatureEngineer:
    """
    Creates prediction features from raw F1 data.
    """

    def __init__(self):
        self.features = None

    def calculate_driver_form(self, recent_results, driver_name):
        """
        Calculate recent form score for a driver based on recent finishes.
        Higher score = better form
        """
        form_score = 0
        positions_map = {'winner': 25, 'second': 18, 'third': 15}

        for _, race in recent_results.iterrows():
            for position, points in positions_map.items():
                if race[position] == driver_name:
                    form_score += points

        return form_score

    def calculate_team_strength(self, constructor_standings, team_name):
        """
        Calculate team strength based on constructor standings.
        Returns normalized score (0-100)
        """
        team_data = constructor_standings[
            constructor_standings['team'] == team_name
        ]

        if team_data.empty:
            return 50.0  # Default neutral score

        team_points = team_data.iloc[0]['points']
        max_points = constructor_standings['points'].max()

        if max_points > 0:
            return (team_points / max_points) * 100
        return 50.0

    def calculate_championship_position_score(self, position):
        """
        Convert championship position to a score.
        Lower position (1st, 2nd) = higher score
        """
        try:
            pos = int(position)
            return max(0, 100 - (pos - 1) * 10)
        except:
            return 50.0

    def calculate_momentum_score(self, recent_results, driver_name):
        """
        Calculate momentum based on improving/declining performance.
        Compares recent race to earlier race.
        """
        driver_positions = []

        for _, race in recent_results.iterrows():
            if race['winner'] == driver_name:
                driver_positions.append(1)
            elif race['second'] == driver_name:
                driver_positions.append(2)
            elif race['third'] == driver_name:
                driver_positions.append(3)
            else:
                driver_positions.append(10)  # Assume outside top 3

        if len(driver_positions) >= 2:
            # Compare most recent vs earlier average
            recent_avg = np.mean(driver_positions[:2])
            earlier_avg = np.mean(driver_positions[2:]) if len(driver_positions) > 2 else recent_avg

            # Momentum: negative if improving (lower position numbers)
            momentum = earlier_avg - recent_avg
            return momentum * 10  # Scale up
        return 0.0

    def apply_circuit_modifiers(self, base_score, circuit_info, team_name):
        """
        Modify prediction based on circuit characteristics.
        Different teams excel at different circuit types.
        """
        modifier = 0.0

        # Team-specific circuit preferences (simplified)
        team_circuit_bonuses = {
            'Red Bull Racing': {'High-Speed': 5, 'Street': 3, 'Mixed': 5},
            'Ferrari': {'High-Speed': 5, 'Street': 4, 'Mixed': 4},
            'Mercedes': {'High-Speed': 4, 'Street': 3, 'Mixed': 4},
            'McLaren': {'High-Speed': 4, 'Street': 4, 'Mixed': 4},
            'Aston Martin': {'High-Speed': 2, 'Street': 2, 'Mixed': 2},
        }

        circuit_type = circuit_info.get('type', 'Mixed')

        if team_name in team_circuit_bonuses:
            modifier = team_circuit_bonuses[team_name].get(circuit_type, 0)

        return base_score + modifier

    def incorporate_team_news(self, base_score, team_news, team_name):
        """
        Adjust score based on recent team developments.
        """
        modifier = 0.0

        for news in team_news:
            if news['team'] == team_name:
                if news['impact'] == 'positive':
                    modifier += 5
                elif news['impact'] == 'negative':
                    modifier -= 5

        return base_score + modifier

    def create_driver_features(self, driver_data, all_data):
        """
        Create comprehensive feature set for a single driver.
        """
        driver_name = driver_data['driver']
        team_name = driver_data['team']

        # Base features from standings
        features = {
            'driver': driver_name,
            'team': team_name,
            'current_points': driver_data['points'],
            'championship_position': int(driver_data['position']),
            'position_score': self.calculate_championship_position_score(
                driver_data['position']
            ),
        }

        # Calculate form from recent races
        features['recent_form'] = self.calculate_driver_form(
            all_data['recent_results'],
            driver_name
        )

        # Calculate momentum
        features['momentum'] = self.calculate_momentum_score(
            all_data['recent_results'],
            driver_name
        )

        # Team strength
        features['team_strength'] = self.calculate_team_strength(
            all_data['constructor_standings'],
            team_name
        )

        # Calculate base prediction score
        base_score = (
            features['position_score'] * 0.3 +
            features['recent_form'] * 0.3 +
            features['team_strength'] * 0.2 +
            features['momentum'] * 0.2
        )

        # Apply circuit modifiers
        score_with_circuit = self.apply_circuit_modifiers(
            base_score,
            all_data['circuit_info'],
            team_name
        )

        # Apply team news impact
        final_score = self.incorporate_team_news(
            score_with_circuit,
            all_data['team_news'],
            team_name
        )

        features['prediction_score'] = final_score

        return features

    def engineer_features(self, raw_data):
        """
        Main method to engineer features from all scraped data.
        Returns: DataFrame with features for all drivers
        """
        print("Engineering prediction features...")

        driver_features_list = []

        # Process each driver in standings
        for _, driver in raw_data['driver_standings'].iterrows():
            driver_features = self.create_driver_features(driver, raw_data)
            driver_features_list.append(driver_features)

        features_df = pd.DataFrame(driver_features_list)

        # Normalize prediction scores to 0-100 range
        max_score = features_df['prediction_score'].max()
        min_score = features_df['prediction_score'].min()

        if max_score > min_score:
            features_df['win_probability'] = (
                (features_df['prediction_score'] - min_score) /
                (max_score - min_score) * 100
            )
        else:
            features_df['win_probability'] = 50.0

        # Sort by prediction score
        features_df = features_df.sort_values('prediction_score', ascending=False)

        self.features = features_df
        print("Feature engineering complete!")

        return features_df

    def get_top_predictions(self, n=5):
        """
        Get top N predicted winners.
        Returns: DataFrame with top predictions
        """
        if self.features is None:
            raise ValueError("Features not yet engineered. Run engineer_features first.")

        return self.features.head(n)[
            ['driver', 'team', 'win_probability', 'prediction_score', 'recent_form', 'momentum']
        ]

    def export_features(self, filepath):
        """
        Export engineered features to CSV.
        """
        if self.features is None:
            raise ValueError("Features not yet engineered.")

        self.features.to_csv(filepath, index=False)
        print(f"Features exported to {filepath}")


if __name__ == "__main__":
    from f1_scraper import F1DataScraper

    # Example usage
    scraper = F1DataScraper()
    raw_data = scraper.get_all_data()

    engineer = F1FeatureEngineer()
    features = engineer.engineer_features(raw_data)

    print("\n=== Engineered Features ===")
    print(features.head())

    print("\n=== Top 5 Predictions ===")
    print(engineer.get_top_predictions(5))
