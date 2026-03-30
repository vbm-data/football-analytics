import os
from pathlib import Path

BASE_DIR = Path(
    os.getenv("STATSBOMB_OPEN_DATA_DIR", "./open-data/data")
)

COMPETITION_ID = int(os.getenv("STATSBOMB_COMPETITION_ID", "2"))
SEASON_ID = int(os.getenv("STATSBOMB_SEASON_ID", "27"))