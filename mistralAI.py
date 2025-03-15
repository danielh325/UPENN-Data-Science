import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

# Simulated data preparation function
def load_data_simulated():
    data = {
        'game_id': [1, 1, 2, 2],
        'Team': ['team_a', 'team_b', 'team_c', 'team_d'],
        'League': ['League1', 'League2', 'League1', 'League2'],
        'home_away': ['home', 'away', 'home', 'away'],
        'game_date': ['2023-01-01', '2023-01-01', '2023-01-02', '2023-01-02'],
        'team_score': [100, 95, 90, 85],
        'opponent_team_score': [95, 100, 85, 90],
        'FGM_2': [20, 18, 19, 17],
        'FGM_3': [10, 12, 11, 9],
        'FTM': [15, 14, 13, 12],
        'BLK': [5, 4, 6, 3],
        'STL': [7, 6, 8, 5],
        'DREB': [25, 24, 26, 23],
        'OREB': [10, 9, 11, 8],
        'AST': [15, 14, 16, 13],
        'TOV': [12, 11, 10, 13],
        'OT_length_min_tot': [0, 0, 0, 0],
        'rest_days': [0, 0, 0, 0],
        'home_away_NS': [1, -1, 1, -1]
    }

    df = pd.DataFrame(data)
    df['team'] = df['Team'].str.lower().str.replace(' ', '_')
    df['League'] = df['League'].fillna('UNMAPPED')

    home = df[df['home_away'] == 'home'].set_index('game_id')
    away = df[df['home_away'] == 'away'].set_index('game_id')
    merged_df = pd.merge(home.add_suffix('_home'), away.add_suffix('_away'),
                         left_index=True, right_index=True)
    return df, merged_df

# Enhanced Composite Elo System with Component Weights
class CompositeElo:
    def __init__(self, teams, components={'shooting': ['FGM_2', 'FGM_3', 'FTM'],
                                          'defense': ['BLK', 'STL', 'DREB', 'OREB'],
                                          'playmaking': ['AST', 'TOV']},
                 component_weights={'shooting': 1.0, 'defense': 1.0, 'playmaking': 1.0}):
        self.base_rating = 1500
        self.components = components
        self.component_weights = component_weights
        self.ratings = {comp: {t: self.base_rating for t in teams} for comp in components}
        self.k = 50
        self.home_adv = 100
        self.uncertainty = {t: 1.0 for t in teams}

    def total_rating(self, team):
        return np.average([self.ratings[comp][team] for comp in self.components],
                          weights=[self.component_weights[comp] for comp in self.components])

    def predict_win_prob(self, team1, team2, home_status=0):
        try:
            rating1 = self.total_rating(team1)
            rating2 = self.total_rating(team2)
            if home_status == 1:
                rating1 += self.home_adv
            elif home_status == -1:
                rating2 += self.home_adv
            return 1 / (1 + 10 ** ((rating2 - rating1)/400))
        except KeyError as e:
            raise ValueError(f"Team not found: {e}")

    def update(self, home_team, away_team, home_stats, away_stats, result):
        for comp in self.components:
            perf_diff = sum(
                home_stats.get(s, 0) - away_stats.get(s, 0)
                for s in self.components[comp]
            )
            norm_diff = np.tanh(perf_diff/50)
            k_adj = self.k * self.uncertainty[home_team] * 1.5
            rh = self.ratings[comp][home_team]
            ra = self.ratings[comp][away_team]
            expected = 1 / (1 + 10 ** ((ra - rh - self.home_adv/3)/400))
            delta = k_adj * (result - expected) * norm_diff
            self.ratings[comp][home_team] = np.clip(rh + delta, 500, 2500)
            self.ratings[comp][away_team] = np.clip(ra - delta, 500, 2500)

# Load simulated data
raw_df, merged_df = load_data_simulated()

# Define parameter ranges for K-factor and Home Advantage
K_values = np.linspace(20, 60, 5)
home_adv_values = np.linspace(40, 120, 5)

# Initialize cost matrix
cost_matrix = np.zeros((len(K_values), len(home_adv_values)))

# Evaluate performance for each combination of K-factor and home advantage
for i, K in enumerate(K_values):
    for j, home_adv in enumerate(home_adv_values):
        elo = CompositeElo(teams=['team_a', 'team_b', 'team_c', 'team_d'],
                           component_weights={'shooting': 1.2, 'defense': 0.9, 'playmaking': 1.0})
        elo.k = K
        elo.home_adv = home_adv

        elo_predictions = []
        actual_outcomes = []

        for _, row in merged_df.iterrows():
            home_stats = {s: row[f'{s}_home'] for comp in elo.components for s in elo.components[comp]}
            away_stats = {s: row[f'{s}_away'] for comp in elo.components for s in elo.components[comp]}
            actual = int(row['team_score_home'] > row['team_score_away'])

            # Store Elo prediction before update
            elo_prob = elo.predict_win_prob(row['team_home'], row['team_away'], home_status=1)
            elo_predictions.append(elo_prob)
            actual_outcomes.append(actual)

            elo.update(row['team_home'], row['team_away'], home_stats, away_stats, actual)

        # Calculate Brier score as the cost
        cost_matrix[i, j] = brier_score_loss(actual_outcomes, elo_predictions)

# Plotting the 3D surface
fig = plt.figure(figsize=(10, 7))
ax = fig.add_subplot(111, projection='3d')
K_grid, home_adv_grid = np.meshgrid(K_values, home_adv_values)
surface = ax.plot_surface(K_grid, home_adv_grid, cost_matrix.T, cmap='viridis', edgecolor='none')

# Set labels and title
ax.set_title('3D Cost Function Surface (Brier Score)')
ax.set_xlabel('K-Factor')
ax.set_ylabel('Home Advantage')
ax.set_zlabel('Brier Score')

# Add a color bar which maps values to colors
fig.colorbar(surface, shrink=0.5, aspect=5)

plt.show()
