import json
import logging


def stage_matches(conn) -> int:
    select_sql = """
        SELECT match_id, raw_json
        FROM ingestion.raw_matches
    """

    insert_sql = """
        INSERT INTO staging.stg_matches (
            match_id,
            match_date,
            kick_off,
            match_week,
            home_team_id,
            home_team_name,
            away_team_id,
            away_team_name,
            home_score,
            away_score,
            competition_id,
            competition_name,
            season_id,
            season_name,
            stadium_name,
            referee_name,
            last_updated
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            match_date = VALUES(match_date),
            kick_off = VALUES(kick_off),
            match_week = VALUES(match_week),
            home_team_id = VALUES(home_team_id),
            home_team_name = VALUES(home_team_name),
            away_team_id = VALUES(away_team_id),
            away_team_name = VALUES(away_team_name),
            home_score = VALUES(home_score),
            away_score = VALUES(away_score),
            competition_id = VALUES(competition_id),
            competition_name = VALUES(competition_name),
            season_id = VALUES(season_id),
            season_name = VALUES(season_name),
            stadium_name = VALUES(stadium_name),
            referee_name = VALUES(referee_name),
            last_updated = VALUES(last_updated)
    """

    read_cursor = conn.cursor(dictionary=True)
    write_cursor = conn.cursor()

    rows = 0

    try:
        read_cursor.execute(select_sql)

        for record in read_cursor.fetchall():
            match = record["raw_json"]

            if isinstance(match, str):
                match = json.loads(match)

            write_cursor.execute(
                insert_sql,
                (
                    match.get("match_id"),
                    match.get("match_date"),
                    match.get("kick_off"),
                    match.get("match_week"),
                    (match.get("home_team") or {}).get("home_team_id"),
                    (match.get("home_team") or {}).get("home_team_name"),
                    (match.get("away_team") or {}).get("away_team_id"),
                    (match.get("away_team") or {}).get("away_team_name"),
                    match.get("home_score"),
                    match.get("away_score"),
                    (match.get("competition") or {}).get("competition_id"),
                    (match.get("competition") or {}).get("competition_name"),
                    (match.get("season") or {}).get("season_id"),
                    (match.get("season") or {}).get("season_name"),
                    (match.get("stadium") or {}).get("name"),
                    (match.get("referee") or {}).get("name"),
                    match.get("last_updated"),
                ),
            )
            rows += 1

        conn.commit()
        logging.info("Staged %s match rows", rows)
        return rows

    except Exception:
        conn.rollback()
        raise
    finally:
        read_cursor.close()
        write_cursor.close()