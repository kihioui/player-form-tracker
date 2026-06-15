"""player-form-tracker — track a player's recent form vs their season baseline."""

from .tracker import PlayerFormTracker, SOCCER_WEIGHTS, BASKETBALL_WEIGHTS, track_form

__all__ = [
    "PlayerFormTracker",
    "SOCCER_WEIGHTS",
    "BASKETBALL_WEIGHTS",
    "track_form",
]
__version__ = "1.0.0"
