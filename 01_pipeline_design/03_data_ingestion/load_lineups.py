import json
from pathlib import Path

from .utils import read_json


def load_lineups(conn, base_dir: Path, match_ids: list[int]):
    cursor = conn.cursor()
    lineups_dir = base_dir / "lineups"

    sql = """
        INSERT INTO ingestion.raw_lineups (
            match_id, raw_json
        )
        VALUES (%s, %s)
        ON DUPLICATE KEY UPDATE
            raw_json = VALUES(raw_json),
            ingested_at = CURRENT_TIMESTAMP
    """

    rows = 0

    for match_id in match_ids:
        path = lineups_dir / f"{match_id}.json"

        if not path.exists():
            continue

        payload = read_json(path)

        cursor.execute(
            sql,
            (
                match_id,
                json.dumps(payload),
            ),
        )
        rows += 1

    conn.commit()
    cursor.close()

    return rows