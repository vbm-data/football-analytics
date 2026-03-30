import json
from pathlib import Path

from .utils import read_json


def load_matches(conn, base_dir: Path, competition_id: int, season_id: int):
    cursor = conn.cursor()

    path = base_dir / "matches" / str(competition_id) / f"{season_id}.json"
    payload = read_json(path)

    sql = """
        INSERT INTO ingestion.raw_matches (
            match_id, competition_id, season_id, raw_json
        )
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            raw_json = VALUES(raw_json),
            ingested_at = CURRENT_TIMESTAMP
    """

    rows = 0

    for match in payload:
        cursor.execute(
            sql,
            (
                match["match_id"],
                competition_id,
                season_id,
                json.dumps(match),
            ),
        )
        rows += 1

    conn.commit()
    cursor.close()

    return rows