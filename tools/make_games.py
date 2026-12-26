"""Turn the competition box scores into docs/games.js for the website. Run from the repository root."""
import json
import re

import pandas as pd

UPPER = "uc smu unc lsu ucf tcu byu usc vcu utep utsa unlv ucla nc njit iupui uab umbc fiu liu uic ucsb se siue ut nc utrgv csun uta wku fau famu suny".split()
FIX = {"Uconn": "UConn", "Umass": "UMass", "Ualbany": "UAlbany", "Ul": "UL", "Iu": "IU", "Siu": "SIU", "Depaul": "DePaul", "Mcneese": "McNeese", "Am": "A&M", "At": "A&T", "Miami Oh": "Miami (OH)", "Francis Pa": "Francis (PA)", "Saint Josephs": "Saint Joseph’s", "Saint Marys": "Saint Mary’s", "Saint Peters": "Saint Peter’s", "St Johns": "St. John’s", "Mount St Marys": "Mount St. Mary’s", "St": "St.", "Hawaii": "Hawai‘i"}


def pretty(slug):
    name = " ".join(w.upper() if w in UPPER else w.capitalize() for w in slug.split("_"))
    for a, b in FIX.items():
        name = re.sub(rf"\b{re.escape(a)}\b(?!\.)", b, name)
    return name


def main():
    d = pd.read_excel("Bombaclatt.xlsx")
    home, away = (d[d.home_away == side].set_index("game_id") for side in ("home", "away"))
    m = home.add_suffix("_h").join(away.add_suffix("_a"), how="inner").sort_values("game_date_h", kind="stable")
    teams = sorted(set(m.Team_h) | set(m.Team_a))
    at, first = {t: i for i, t in enumerate(teams)}, m.game_date_h.min()
    games = [[(g.game_date_h - first).days, at[g.Team_h], at[g.Team_a], int(g.team_score_h), int(g.opponent_team_score_h), int(g.home_away_NS_h == 0)] for _, g in m.iterrows()]
    with open("docs/games.js", "w") as f:
        f.write("// Made by tools/make_games.py. Each game: day of the season, home team, away team, home points, away points, neutral court.\n")
        f.write(f"export const first = '{first:%Y-%m-%d}';\nexport const teams = {json.dumps([pretty(t) for t in teams], ensure_ascii=False, separators=(',', ':'))};\n")
        f.write(f"export const games = {json.dumps(games, separators=(',', ':'))};\n")
    print(len(games), "games", len(teams), "teams")


if __name__ == "__main__":
    main()
