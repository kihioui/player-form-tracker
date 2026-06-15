"""Track whether a player is hot, cold, or holding steady.

Each match is reduced to a single performance rating (a weighted sum of the box
score — fully configurable, so the same engine works for football, basketball,
or anything else). Recent form is a recency-weighted average of the last few
matches, compared against the player's season-long baseline and normalized to a
0-100 form score, with a separate consistency score for how streaky they are.
"""

from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Sequence

import numpy as np

# Stat -> points. Defaults tuned for football/soccer; swap for any sport.
SOCCER_WEIGHTS: Dict[str, float] = {
    "goals": 4.0,
    "assists": 3.0,
    "shots": 0.4,
}

BASKETBALL_WEIGHTS: Dict[str, float] = {
    "points": 1.0,
    "rebounds": 1.2,
    "assists": 1.5,
    "steals": 2.0,
    "turnovers": -1.0,
}

_STATUS = [
    (80, "HOT_STREAK", "On fire — performing well above their season level."),
    (60, "IN_FORM", "In good form — trending above baseline."),
    (40, "AVERAGE", "Around their usual level — nothing unusual."),
    (20, "OUT_OF_FORM", "Below par — recent output is under baseline."),
    (-1, "SLUMP", "Cold streak — well below their season level."),
]


def _to_date(value) -> datetime:
    if isinstance(value, datetime):
        return value
    if hasattr(value, "isoformat") and not isinstance(value, str):
        return datetime(value.year, value.month, value.day)
    return datetime.fromisoformat(str(value))


def _status_for(form_score: float):
    for threshold, label, note in _STATUS:
        if form_score >= threshold:
            return label, note
    return _STATUS[-1][1], _STATUS[-1][2]


class PlayerFormTracker:
    """Track recent form against a season baseline.

    Parameters
    ----------
    stat_weights:
        Mapping of stat name -> points, used to rate each match. Defaults to
        :data:`SOCCER_WEIGHTS`. Pass your own for any sport.
    recent_n:
        Number of most-recent matches that count as "recent form" (default 5).
    sensitivity:
        Percent-above-baseline that maps to a strong form score (default 50).
    per_90:
        If True and ``minutes_played`` is present, ratings are scaled to a
        per-90-minutes basis so a sub who scored in 20 minutes isn't penalized.
    """

    def __init__(
        self,
        stat_weights: Dict[str, float] | None = None,
        recent_n: int = 5,
        sensitivity: float = 50.0,
        per_90: bool = False,
    ):
        self.stat_weights = dict(stat_weights) if stat_weights else dict(SOCCER_WEIGHTS)
        self.recent_n = max(1, int(recent_n))
        self.sensitivity = float(sensitivity)
        self.per_90 = bool(per_90)

    def _rating(self, match: Dict) -> float:
        rating = sum(self.stat_weights.get(k, 0.0) * float(match.get(k, 0.0)) for k in self.stat_weights)
        if self.per_90:
            minutes = float(match.get("minutes_played", 0) or 0)
            if minutes > 0:
                rating *= 90.0 / minutes
        return float(rating)

    def track(self, matches: Sequence[Dict]) -> Dict:
        """Analyze a list of match dicts (e.g. keys ``date``, ``goals``,
        ``assists``, ``minutes_played``, ``shots``)."""
        if not matches:
            raise ValueError("no matches provided")

        rows = sorted(matches, key=lambda m: _to_date(m["date"]))
        ratings = np.array([self._rating(m) for m in rows], dtype=float)

        baseline = float(np.mean(ratings))
        recent = rows[-self.recent_n :]
        recent_ratings = ratings[-self.recent_n :]

        # Recency weighting: most recent match weighted highest (linear ramp).
        w = np.arange(1, len(recent_ratings) + 1, dtype=float)
        recent_form = float(np.sum(w * recent_ratings) / np.sum(w))

        denom = abs(baseline) if baseline != 0 else 1.0
        vs_baseline_pct = round((recent_form - baseline) / denom * 100.0, 2)

        # 0-100 form score: 50 == at baseline, squashed so extremes saturate.
        form_score = round(float(50.0 + 50.0 * np.tanh(vs_baseline_pct / self.sensitivity)), 2)
        status, note = _status_for(form_score)

        # Consistency: low variation among recent matches => high score.
        cv = float(np.std(recent_ratings) / (abs(np.mean(recent_ratings)) + 1e-9))
        consistency_score = round(float(100.0 * (1.0 - np.tanh(cv))), 2)

        best_i = int(np.argmax(recent_ratings))
        worst_i = int(np.argmin(recent_ratings))

        return {
            "form_score": form_score,
            "status": status,
            "consistency_score": consistency_score,
            "vs_baseline_pct": vs_baseline_pct,
            "season_baseline_rating": round(baseline, 2),
            "recent_form_rating": round(recent_form, 2),
            "best_recent_match": self._match_summary(recent[best_i], recent_ratings[best_i]),
            "worst_recent_match": self._match_summary(recent[worst_i], recent_ratings[worst_i]),
            "note": note,
        }

    def _match_summary(self, match: Dict, rating: float) -> Dict:
        summary = {"date": str(match.get("date")), "rating": round(float(rating), 2)}
        for k in self.stat_weights:
            if k in match:
                summary[k] = match[k]
        return summary


def track_form(matches: Sequence[Dict], **kwargs) -> Dict:
    """Convenience wrapper around :class:`PlayerFormTracker`."""
    return PlayerFormTracker(**kwargs).track(matches)
