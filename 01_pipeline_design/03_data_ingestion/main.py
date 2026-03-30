import logging

from .config import BASE_DIR, COMPETITION_ID, SEASON_ID
from .db import get_connection
from .load_matches import load_matches
from .load_events import load_events
from .load_lineups import load_lineups
from .utils import read_json


logging.basicConfig(level=logging.INFO)


def get_match_ids(base_dir, competition_id, season_id):
    path = base_dir / "matches" / str(competition_id) / f"{season_id}.json"
    payload = read_json(path)
    return [m["match_id"] for m in payload]


def run():
    conn = get_connection()

    try:
        logging.info("Loading matches...")
        match_rows = load_matches(conn, BASE_DIR, COMPETITION_ID, SEASON_ID)

        match_ids = get_match_ids(BASE_DIR, COMPETITION_ID, SEASON_ID)
        logging.info("Resolved %s match_ids", len(match_ids))

        logging.info("Loading events...")
        event_rows = load_events(conn, BASE_DIR, match_ids)

        logging.info("Loading lineups...")
        lineup_rows = load_lineups(conn, BASE_DIR, match_ids)

        logging.info(
            "Load complete: matches=%s, events=%s, lineups=%s",
            match_rows,
            event_rows,
            lineup_rows,
        )

    finally:
        conn.close()


if __name__ == "__main__":
    run()