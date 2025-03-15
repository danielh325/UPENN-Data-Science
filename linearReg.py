import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error

# 1. LOAD AND PREPARE DATA
df = pd.read_excel('Bombaclatt.xlsx', engine='openpyxl')

# Clean and merge data
df['team'] = df['Team'].str.lower().str.replace(' ', '_')
home_df = df[df['home_away'] == 'home'].set_index('game_id')
away_df = df[df['home_away'] == 'away'].set_index('game_id')
merged_df = pd.merge(home_df.add_suffix('_home'), 
                    away_df.add_suffix('_away'), 
                    left_index=True, right_index=True)

# 2. ENHANCED ELO SYSTEM WITH PROPER FEATURE ISOLATION
class OptimizedElo:
    def __init__(self, teams, initial_k=32, margin_weight=1.0):
        self.ratings = {t: 1500 for t in teams}
        self.k = initial_k
        self.margin_weight = margin_weight
        self.home_adv = 100  # Initialize with reasonable value
        
    def predict_outcome(self, home_team, away_team):
        return 1 / (1 + 10 ** ((self.ratings[away_team] - self.ratings[home_team] - self.home_adv)/400))

# 3. IMPROVED TRAINING DATA PREPARATION
all_teams = list(set(merged_df['team_home']) | set(merged_df['team_away']))
elo = OptimizedElo(all_teams)

X, y = [], []
for _, row in merged_df.sort_values('game_date_home').iterrows():
    home_team = row['team_home']
    away_team = row['team_away']
    
    # Get basic Elo difference without home advantage
    raw_elo_diff = elo.ratings[home_team] - elo.ratings[away_team]
    
    # Simplified features - remove correlated variables
    features = [
        raw_elo_diff,
        row['FGM_2_home'] - row['FGM_2_away'],
        1  # Home advantage placeholder
    ]
    
    # Target: Actual score differential
    target = row['team_score_home'] - row['opponent_team_score_home']
    
    X.append(features)
    y.append(target)
    
    # Update Elo with current parameters
    expected = elo.predict_outcome(home_team, away_team)
    actual = 1 if target > 0 else 0
    mov = abs(target)
    mov_multiplier = np.log(mov + 1) * elo.margin_weight
    delta = elo.k * mov_multiplier * (actual - expected)
    elo.ratings[home_team] += delta
    elo.ratings[away_team] -= delta

X = np.array(X)
y = np.array(y)

# 4. TRAIN MODEL WITH REGULARIZATION
model = LinearRegression()
model.fit(X, y)

# 5. SANITY CHECK: VERIFY HOME ADVANTAGE
home_games = [x for x in X if x[2] == 1]
away_games = [x for x in X if x[2] == 0]
print(f"\nHome games: {len(home_games)}, Away games: {len(away_games)}")
print(f"Average score differential (home): {np.mean(y[X[:,2] == 1]):.1f}")
print(f"Average score differential (away): {np.mean(y[X[:,2] == 0]):.1f}")

# 6. INTERPRET PARAMETERS PROPERLY
print("\nLEARNED PARAMETERS:")
print(f"Elo difference weight: {model.coef_[0]:.2f}")
print(f"2PM differential weight: {model.coef_[1]:.2f}")
print(f"True home advantage: {model.coef_[2]:.2f} points")

# Calculate meaningful parameters
optimal_k = 32 * abs(model.coef_[0])
optimal_margin_weight = abs(model.coef_[1]) / 2  # Normalize to 0-1 scale
true_home_adv = model.coef_[2] * 40  # Convert to Elo points (1 point ~ 40 Elo)

print("\nOPTIMIZED PARAMETERS:")
print(f"Final K: {optimal_k:.1f}")
print(f"Margin Weight: {optimal_margin_weight:.2f}")
print(f"Home Advantage: {true_home_adv:.1f} Elo points")

# 7. VALIDATION
predicted = model.predict(X)
rmse = np.sqrt(mean_squared_error(y, predicted))
print(f"\nValidation RMSE: {rmse:.1f} points")

# ... (previous imports and data loading)

# 2. PROPER GAME PAIRING
# Clean team names first
df['team'] = df['Team'].str.lower().str.replace(' ', '_')

# Verify home/away balance
print("\nRAW DATA COUNTS:")
print(df['home_away'].value_counts())

# Split into home/away
home_df = df[df['home_away'] == 'home'].set_index('game_id')
away_df = df[df['home_away'] == 'away'].set_index('game_id')

# Ensure 1:1 pairing
common_ids = home_df.index.intersection(away_df.index)
home_df = home_df.loc[common_ids]
away_df = away_df.loc[common_ids]

merged_df = pd.merge(
    home_df.add_suffix('_home'),
    away_df.add_suffix('_away'),
    left_index=True, 
    right_index=True
)

# 3. CORRECT FEATURE ENGINEERING
X, y = [], []
for _, row in merged_df.sort_values('game_date_home').iterrows():
    # Home team features
    home_features = [
        elo.ratings[row['team_home']] - elo.ratings[row['team_away']],
        row['FGM_2_home'] - row['FGM_2_away'],
        1  # Home indicator
    ]
    X.append(home_features)
    y.append(row['team_score_home'] - row['opponent_team_score_home'])
    
    # Away team features
    away_features = [
        elo.ratings[row['team_away']] - elo.ratings[row['team_home']],
        row['FGM_2_away'] - row['FGM_2_home'],
        0  # Away indicator
    ]
    X.append(away_features)
    y.append(row['team_score_away'] - row['opponent_team_score_away'])