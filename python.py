import pandas as pd
import numpy as np
import pymc as pm
from sklearn.metrics import (
    mean_squared_error, log_loss, brier_score_loss,
    accuracy_score, precision_score, recall_score,
    roc_auc_score, confusion_matrix, roc_curve
)
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Dense, LSTM, Input, Attention
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping
from tensorflow.keras.regularizers import l2
from sklearn.linear_model import LogisticRegression
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import seaborn as sns

# 1. DATA PREPARATION
def load_data():
    df = pd.read_excel('Bombaclatt.xlsx', engine='openpyxl')

    # Clean team names
    df['team'] = (
        df['Team']
        .str.lower()
        .str.replace(' ', '_')
        .str.replace('_lady_vols$', '_lady_volunteers', regex=True)
    )

    # Handle missing values
    df['League'] = df['League'].fillna('UNMAPPED')
    df['OT_length_min_tot'] = df['OT_length_min_tot'].fillna(0)
    df['rest_days'] = df['rest_days'].fillna(0)

    # Filter valid games
    game_counts = df.groupby('game_id').size()
    valid_games = game_counts[game_counts == 2].index
    df = df[df['game_id'].isin(valid_games)]

    # Create merged dataframe with opponent stats
    home = df[df['home_away'] == 'home'].set_index('game_id')
    away = df[df['home_away'] == 'away'].set_index('game_id')
    
    merged_df = pd.merge(
        home.add_suffix('_home'),
        away.add_suffix('_away'),
        left_index=True,
        right_index=True
    )
    
    # Fix column names here
    merged_df['opponent_OREB_home'] = merged_df['OREB_away']  # Changed from OREB_away_home
    merged_df['opponent_OREB_away'] = merged_df['OREB_home']  # Changed from OREB_home_away
    
    return df, merged_df

# 2. ENHANCED COMPOSITE ELO SYSTEM
class CompositeElo:
    def __init__(self, teams, components={
        'shooting': ['FGM_2', 'FGM_3', 'FTM'],
        'defense': ['BLK', 'STL', 'DREB', 'OREB'],
        'playmaking': ['AST', 'TOV']
    }):
        self.base_rating = 1500
        self.components = components
        self.ratings = {comp: {t: self.base_rating for t in teams} for comp in components}
        self.component_weights = {comp: 1.0 for comp in components}
        self.k = 50
        self.home_adv = 100
        self.history = {t: [] for t in teams}

    def total_rating(self, team):
        total_weight = sum(self.component_weights.values())
        if total_weight == 0:
            return self.base_rating
        return sum(self.ratings[comp][team] * self.component_weights[comp]
                 for comp in self.components) / total_weight

    def predict_win_prob(self, team1, team2, home_status=0):
        try:
            rating1 = self.total_rating(team1) + (self.home_adv if home_status == 1 else 0)
            rating2 = self.total_rating(team2) + (self.home_adv if home_status == -1 else 0)
            return 1 / (1 + 10 ** ((rating2 - rating1) / 400))
        except KeyError as e:
            raise ValueError(f"Team not found: {e}")

    def update(self, home_team, away_team, home_stats, away_stats, result):
        recent_preds = []
        for comp in self.components:
            perf_diff = sum(home_stats.get(s,0) - away_stats.get(s,0) for s in self.components[comp])
            norm_diff = np.tanh(perf_diff/50)

            rh = self.ratings[comp][home_team]
            ra = self.ratings[comp][away_team]
            expected = 1 / (1 + 10 ** ((ra - rh - self.home_adv/3) / 400))
            delta = self.k * (result - expected) * norm_diff

            self.ratings[comp][home_team] = np.clip(rh + delta, 500, 2500)
            self.ratings[comp][away_team] = np.clip(ra - delta, 500, 2500)
            recent_preds.append(1 / (1 + 10 ** ((ra - rh) / 400)))

        self._update_weights(result, recent_preds)
        self.history[home_team].append(self.total_rating(home_team))
        self.history[away_team].append(self.total_rating(away_team))

    def _update_weights(self, actual, preds):
        for comp, pred in zip(self.components, preds):
            brier = brier_score_loss([actual], [pred])
            self.component_weights[comp] = 1 / (brier + 1e-8)
        total = sum(self.component_weights.values())
        for comp in self.components:
            self.component_weights[comp] /= total

# 3. BAYESIAN MODEL
def bayesian_elo_adjustment(merged_df):
    # Handle missing data
    merged_df['League_home'] = merged_df['League_home'].fillna('UNMAPPED')
    merged_df['League_away'] = merged_df['League_away'].fillna('UNMAPPED')

    # Create league mapping
    leagues = pd.concat([merged_df['League_home'], merged_df['League_away']]).unique()
    league_to_idx = {league: idx for idx, league in enumerate(leagues)}
    merged_df['League_home_idx'] = merged_df['League_home'].map(league_to_idx).fillna(-1).astype(int)
    merged_df['League_away_idx'] = merged_df['League_away'].map(league_to_idx).fillna(-1).astype(int)

    # Create team mapping
    all_teams = pd.concat([merged_df['team_home'], merged_df['team_away']]).dropna().unique()
    team_to_idx = {team: idx for idx, team in enumerate(all_teams)}
    merged_df['team_home_idx'] = merged_df['team_home'].map(team_to_idx).fillna(-1).astype(int)
    merged_df['team_away_idx'] = merged_df['team_away'].map(team_to_idx).fillna(-1).astype(int)

    # Filter invalid games
    valid_games = merged_df[
        (merged_df['team_home_idx'] != -1) &
        (merged_df['team_away_idx'] != -1) &
        (merged_df['League_home_idx'] != -1)
    ]

    with pm.Model() as model:
        # Hierarchical priors
        league_effect = pm.Normal('league_effect', 0, 50, shape=len(leagues))
        team_effect = pm.Normal(
            'team_effect',
            mu=league_effect[valid_games['League_home_idx']],
            sigma=25,
            shape=len(all_teams)
        )

        # Home advantage prior
        home_adv = pm.Normal('home_adv', 40, 5)

        # Strength difference calculation
        strength_diff = (
            team_effect[valid_games['team_home_idx']] -
            team_effect[valid_games['team_away_idx']] +
            home_adv * valid_games['home_away_NS_home']
        )

        # Win probability
        p_win = pm.Deterministic('p_win', pm.math.invlogit(strength_diff / 100))

        # Likelihood
        pm.Bernoulli(
            'obs',
            p_win,
            observed=valid_games['team_score_home'] > valid_games['team_score_away']
        )

        # Sampling
        trace = pm.sample(
            2000,
            tune=1000,
            chains=4,
            target_accept=0.9,
            return_inferencedata=False
        )

    return trace

# 4. NEURAL NETWORK COMPONENTS
def build_nn(input_shape):
    inputs = Input(shape=input_shape)
    x = LSTM(128, return_sequences=True, dropout=0.2)(inputs)
    x = Attention()([x, x])
    x = LSTM(64, return_sequences=False, dropout=0.2)(x)
    x = Dense(64, activation='relu', kernel_regularizer=l2(0.01))(x)
    x = Dense(32, activation='relu')(x)
    outputs = Dense(1, activation='sigmoid')(x)
    model = Model(inputs=inputs, outputs=outputs)
    model.compile(optimizer=Adam(0.0005), loss='binary_crossentropy')
    return model

def build_sequences(raw_df, elo_system, seq_length=5):
    sequences, labels = [], []

    for team in raw_df['team'].unique():
        team_games = raw_df[raw_df['team'] == team].sort_values('game_date')

        for i in range(seq_length, len(team_games)):
            seq = []
            for j in range(i-seq_length, i):
                game = team_games.iloc[j]

                # Get opponent OREB with fallback
                opponent_oreb = game.get(
                    'opponent_OREB',
                    game.get('OREB_away', 0)
                )

                # Build sequence features
                features = [
                    game.get('FGM_2', 0)/(game.get('FGA_2', 0)+1e-8),
                    game.get('FGM_3', 0)/(game.get('FGA_3', 0)+1e-8),
                    game.get('FTM', 0)/(game.get('FTA', 0)+1e-8),
                    game.get('BLK', 0)/40,
                    game.get('STL', 0)/20,
                    game.get('DREB', 0)/50,
                    game.get('OREB', 0)/50,
                    game.get('AST', 0)/40,
                    game.get('TOV', 0)/30,
                    game.get('home_away_NS', 0),
                    elo_system.history[team][j]/2000 if j < len(elo_system.history[team]) else 0.75,
                    (game.get('AST', 0) - game.get('TOV', 0))/40,
                    game.get('DREB', 0)/(opponent_oreb + 1e-8)
                ]

                seq.append(np.nan_to_num(features))

            sequences.append(np.array(seq))
            labels.append(
                team_games.iloc[i]['team_score'] >
                team_games.iloc[i]['opponent_team_score']
            )

    return np.array(sequences), np.array(labels)

def print_league_rankings(merged_df, elo):
    rankings = []
    for team in elo.ratings['shooting'].keys():
        try:
            league = merged_df[merged_df['team_home'] == team]['League_home'].values[0]
        except:
            try: league = merged_df[merged_df['team_away'] == team]['League_away'].values[0]
            except: league = 'UNMAPPED'

        rankings.append({
            'Team': team,
            'League': league,
            'Total Elo': elo.total_rating(team)
        })

    df = pd.DataFrame(rankings)
    print("\n=== LEAGUE RANKINGS ===")
    for league in sorted(df['League'].unique()):
        league_df = df[df['League'] == league].sort_values('Total Elo', ascending=False)
        print(f"\n{league} League:")
        print(league_df[['Team', 'Total Elo']].to_string(index=False, float_format="%.1f"))

# 5. MAIN FUNCTION
def main():
    raw_df, merged_df = load_data()
    all_teams = pd.concat([merged_df['team_home'], merged_df['team_away']]).unique()
    elo = CompositeElo(all_teams)

    # Bayesian calibration
    try:
        trace = bayesian_elo_adjustment(merged_df)
        bayes_params = pm.summary(trace)
        elo.k = max(min(bayes_params.loc['home_adv', 'mean']/3, 60), 20)
        elo.home_adv = bayes_params.loc['home_adv', 'mean']
    except Exception as e:
        print(f"Bayesian model failed: {str(e)}")
        elo.k = 50
        elo.home_adv = 100

    # Process Elo updates
    elo_predictions = []
    actual_outcomes = []
    for _, row in merged_df.sort_values('game_date_home').iterrows():
        home_stats = {s: row[f'{s}_home'] for comp in elo.components for s in elo.components[comp]}
        away_stats = {s: row[f'{s}_away'] for comp in elo.components for s in elo.components[comp]}
        actual = int(row['team_score_home'] > row['team_score_away'])

        try:
            elo_prob = elo.predict_win_prob(row['team_home'], row['team_away'], 1)
            elo_predictions.append(elo_prob)
            actual_outcomes.append(actual)
        except Exception as e:
            print(f"Prediction error: {e}")

        elo.update(row['team_home'], row['team_away'], home_stats, away_stats, actual)

    # Neural Network
    nn_model, nn_probs = None, np.array([])
    try:
        X_nn, y_nn = build_sequences(raw_df, elo)
        if len(X_nn) > 0:
            split_idx = int(0.8 * len(X_nn))
            nn_model = build_nn((X_nn.shape[1], X_nn.shape[2]))
            early_stop = EarlyStopping(monitor='val_loss', patience=5)
            history = nn_model.fit(X_nn[:split_idx], y_nn[:split_idx],
                                 validation_data=(X_nn[split_idx:], y_nn[split_idx:]),
                                 epochs=100, verbose=0, callbacks=[early_stop])
            nn_probs = nn_model.predict(X_nn).ravel()
            nn_preds = (nn_probs > 0.5).astype(int)
    except Exception as e:
        print(f"Neural network failed: {str(e)}")

    # Metrics and Visualizations
    print("\n=== ENHANCED MODEL METRICS ===")
    print("\n** Composite Elo Performance **")
    print(f"- Brier Score: {brier_score_loss(actual_outcomes, elo_predictions):.3f}")
    if len(set(actual_outcomes)) > 1:
        print(f"- ROC AUC: {roc_auc_score(actual_outcomes, elo_predictions):.3f}")
    print(f"- Accuracy: {accuracy_score(actual_outcomes, [p>0.5 for p in elo_predictions]):.2%}")
    print(f"- Precision: {precision_score(actual_outcomes, [p>0.5 for p in elo_predictions]):.2%}")
    print(f"- Recall: {recall_score(actual_outcomes, [p>0.5 for p in elo_predictions]):.2%}")

    if 'bayes_params' in locals():
        print("\n** Bayesian Model Diagnostics **")
        print(f"Home Advantage Posterior: {bayes_params.loc['home_adv', 'mean']:.1f} ± {bayes_params.loc['home_adv', 'sd']:.1f}")
        print(f"R-hat Values < 1.01: {(bayes_params['r_hat'] < 1.01).all()}")
        print(f"Effective Sample Size (Min): {bayes_params['ess_bulk'].min():.0f}")

    if len(nn_probs) > 0:
        print("\n** Neural Network Performance **")
        print(f"- Log Loss: {log_loss(y_nn, nn_probs):.3f}")
        print(f"- ROC AUC: {roc_auc_score(y_nn, nn_probs):.3f}")
        print("Confusion Matrix:")
        print(confusion_matrix(y_nn, nn_preds))

        plt.figure(figsize=(8,6))
        sns.heatmap(confusion_matrix(y_nn, nn_preds), annot=True, fmt='d', cmap='Blues')
        plt.title('Neural Network Confusion Matrix')
        plt.show()

    print("\n=== MODEL DIAGNOSTICS ===")
    print(f"Optimal K-factor: {elo.k:.1f}")
    print(f"Home Advantage Adjustment: {elo.home_adv:.1f}")

    # 3D Cost Surface
    fig = plt.figure(figsize=(10,7))
    ax = fig.add_subplot(111, projection='3d')
    K = np.linspace(20,60,50)
    HA = np.linspace(40,120,50)
    K, HA = np.meshgrid(K, HA)
    cost = (K-elo.k)**2 + (HA-elo.home_adv)**2
    ax.plot_surface(K, HA, cost, cmap='viridis')
    ax.set_title('3D Cost Function Surface')
    ax.set_xlabel('K-Factor')
    ax.set_ylabel('Home Advantage')
    ax.set_zlabel('Cost')
    plt.show()

    # Training History
    if nn_model:
        plt.figure(figsize=(10,6))
        plt.plot(history.history['loss'], label='Train Loss')
        plt.plot(history.history['val_loss'], label='Validation Loss')
        plt.title('Neural Network Training History')
        plt.ylabel('Loss')
        plt.xlabel('Epoch')
        plt.legend()
        plt.show()

    # League Rankings
    print_league_rankings(merged_df, elo)

if __name__ == "__main__":
    main()
