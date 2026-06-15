"""A striker on a hot streak (soccer), plus the same engine reused for an NBA
player via a different stat-weight config."""

from player_form_tracker import PlayerFormTracker, BASKETBALL_WEIGHTS

# --- Soccer: a striker whose last few games are well above his season norm ---
season = [
    {"date": "2026-03-01", "goals": 0, "assists": 1, "minutes_played": 90, "shots": 2},
    {"date": "2026-03-08", "goals": 1, "assists": 0, "minutes_played": 90, "shots": 3},
    {"date": "2026-03-15", "goals": 0, "assists": 0, "minutes_played": 75, "shots": 1},
    {"date": "2026-03-22", "goals": 1, "assists": 1, "minutes_played": 90, "shots": 4},
    {"date": "2026-03-29", "goals": 0, "assists": 0, "minutes_played": 60, "shots": 2},
    # recent five — a clear hot streak
    {"date": "2026-04-05", "goals": 2, "assists": 1, "minutes_played": 90, "shots": 5},
    {"date": "2026-04-12", "goals": 1, "assists": 2, "minutes_played": 90, "shots": 4},
    {"date": "2026-04-19", "goals": 2, "assists": 0, "minutes_played": 90, "shots": 6},
    {"date": "2026-04-26", "goals": 1, "assists": 1, "minutes_played": 88, "shots": 3},
    {"date": "2026-05-03", "goals": 3, "assists": 1, "minutes_played": 90, "shots": 7},
]

print("Soccer striker:")
result = PlayerFormTracker().track(season)
for k, v in result.items():
    print(f"  {k:<24}: {v}")

# --- Basketball: same engine, different config ------------------------------
nba = [
    {"date": "2026-01-02", "points": 18, "rebounds": 5, "assists": 6, "steals": 1, "turnovers": 3},
    {"date": "2026-01-05", "points": 22, "rebounds": 4, "assists": 7, "steals": 2, "turnovers": 2},
    {"date": "2026-01-08", "points": 15, "rebounds": 6, "assists": 5, "steals": 0, "turnovers": 4},
    {"date": "2026-01-11", "points": 12, "rebounds": 3, "assists": 4, "steals": 1, "turnovers": 5},
    {"date": "2026-01-14", "points": 9, "rebounds": 2, "assists": 3, "steals": 0, "turnovers": 4},
    {"date": "2026-01-17", "points": 8, "rebounds": 3, "assists": 2, "steals": 0, "turnovers": 3},
]

print("\nNBA guard (basketball config):")
result = PlayerFormTracker(stat_weights=BASKETBALL_WEIGHTS, recent_n=3).track(nba)
for k, v in result.items():
    print(f"  {k:<24}: {v}")
