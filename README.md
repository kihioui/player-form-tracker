# player-form-tracker

**Tells you if a player is hot, cold, or just average right now — by comparing their recent matches against their own season baseline. Sport-agnostic: configure the stat weights and it works for football, basketball, or anything with a box score.**

```python
from player_form_tracker import PlayerFormTracker

season = [
    {"date": "2026-03-01", "goals": 0, "assists": 1, "minutes_played": 90, "shots": 2},
    {"date": "2026-03-08", "goals": 1, "assists": 0, "minutes_played": 90, "shots": 3},
    {"date": "2026-03-15", "goals": 0, "assists": 0, "minutes_played": 75, "shots": 1},
    {"date": "2026-03-22", "goals": 1, "assists": 1, "minutes_played": 90, "shots": 4},
    {"date": "2026-04-05", "goals": 2, "assists": 1, "minutes_played": 90, "shots": 5},
    {"date": "2026-04-12", "goals": 1, "assists": 2, "minutes_played": 90, "shots": 4},
    {"date": "2026-04-19", "goals": 2, "assists": 0, "minutes_played": 90, "shots": 6},
    {"date": "2026-05-03", "goals": 3, "assists": 1, "minutes_played": 90, "shots": 7},
]

print(PlayerFormTracker().track(season))
```

## Sample output

```text
Soccer striker:
  form_score              : 91.07
  status                  : HOT_STREAK
  consistency_score       : 74.26
  vs_baseline_pct         : 58.06
  season_baseline_rating  : 7.98
  recent_form_rating      : 12.61
  best_recent_match       : {'date': '2026-05-03', 'rating': 17.8, 'goals': 3, 'assists': 1, 'shots': 7}
  worst_recent_match      : {'date': '2026-04-26', 'rating': 8.2, 'goals': 1, 'assists': 1, 'shots': 3}
  note                    : On fire — performing well above their season level.
```

## How it works

1. **One rating per match.** Each match's box score is collapsed into a single performance rating — a weighted sum of the stats (`goals×4 + assists×3 + shots×0.4` by default). Optionally normalize to a per-90-minutes basis so a substitute isn't penalized for fewer minutes.
2. **Season baseline.** The mean rating across every match in the dataset — the player's "normal".
3. **Recent form.** A **recency-weighted** average of the last `recent_n` matches (default 5), so last weekend counts more than a month ago.
4. **Form score (0–100).** The percent gap between recent form and baseline, squashed with `tanh` onto a 0–100 scale where **50 = exactly at baseline**.
5. **Consistency score (0–100).** Based on how much the recent ratings vary — a steady performer scores high, a boom-or-bust player scores low, even if their average is the same.

## Interpreting the result

| Form score | Status | Meaning |
|-----------:|--------|---------|
| `80–100` | **HOT_STREAK** | Well above their season level |
| `60–80`  | **IN_FORM** | Trending above baseline |
| `40–60`  | **AVERAGE** | Around their usual level |
| `20–40`  | **OUT_OF_FORM** | Below par recently |
| `0–20`   | **SLUMP** | Cold streak, well below baseline |

`consistency_score` is independent of form: a player can be `IN_FORM` but inconsistent (streaky), or `AVERAGE` but rock-steady.

## Any sport — just change the weights

```python
from player_form_tracker import PlayerFormTracker, BASKETBALL_WEIGHTS

# Same engine, basketball box score
PlayerFormTracker(stat_weights=BASKETBALL_WEIGHTS, recent_n=3).track(nba_games)
# -> {'form_score': 14.43, 'status': 'SLUMP', ...}
```

`SOCCER_WEIGHTS` and `BASKETBALL_WEIGHTS` ship as presets; pass any `{stat: points}` dict for your own sport.

## Install & run

```bash
pip install -r requirements.txt
PYTHONPATH=. python example.py
```

---

Built by Otmane Kihi — [github.com/kihioui](https://github.com/kihioui)
