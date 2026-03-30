import json
import logging

from .utils import get_nested, get_location_value


def stage_events(conn) -> int:
    select_sql = """
        SELECT match_id, raw_json
        FROM ingestion.raw_events
    """

    insert_sql = """
        INSERT INTO staging.stg_events (
            event_id,
            match_id,
            event_index,
            period,
            minute,
            second,
            timestamp,
            event_type,
            possession,
            team_id,
            team_name,
            player_id,
            player_name,
            position_name,
            location_x,
            location_y,
            duration,
            under_pressure,
            counterpress,
            pass_length,
            pass_angle,
            pass_end_x,
            pass_end_y,
            pass_outcome,
            pass_cross,
            pass_switch,
            pass_through_ball,
            pass_shot_assist,
            pass_goal_assist,
            shot_xg,
            shot_outcome,
            shot_end_x,
            shot_end_y,
            carry_end_x,
            carry_end_y
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            event_index = VALUES(event_index),
            period = VALUES(period),
            minute = VALUES(minute),
            second = VALUES(second),
            timestamp = VALUES(timestamp),
            event_type = VALUES(event_type),
            possession = VALUES(possession),
            team_id = VALUES(team_id),
            team_name = VALUES(team_name),
            player_id = VALUES(player_id),
            player_name = VALUES(player_name),
            position_name = VALUES(position_name),
            location_x = VALUES(location_x),
            location_y = VALUES(location_y),
            duration = VALUES(duration),
            under_pressure = VALUES(under_pressure),
            counterpress = VALUES(counterpress),
            pass_length = VALUES(pass_length),
            pass_angle = VALUES(pass_angle),
            pass_end_x = VALUES(pass_end_x),
            pass_end_y = VALUES(pass_end_y),
            pass_outcome = VALUES(pass_outcome),
            pass_cross = VALUES(pass_cross),
            pass_switch = VALUES(pass_switch),
            pass_through_ball = VALUES(pass_through_ball),
            pass_shot_assist = VALUES(pass_shot_assist),
            pass_goal_assist = VALUES(pass_goal_assist),
            shot_xg = VALUES(shot_xg),
            shot_outcome = VALUES(shot_outcome),
            shot_end_x = VALUES(shot_end_x),
            shot_end_y = VALUES(shot_end_y),
            carry_end_x = VALUES(carry_end_x),
            carry_end_y = VALUES(carry_end_y)
    """

    read_cursor = conn.cursor(dictionary=True)
    write_cursor = conn.cursor()

    rows = 0

    try:
        read_cursor.execute(select_sql)

        for record in read_cursor.fetchall():
            match_id = record["match_id"]
            events = record["raw_json"]

            if isinstance(events, str):
                events = json.loads(events)

            for event in events:
                location = event.get("location")
                pass_end_location = get_nested(event, "pass", "end_location")
                shot_end_location = get_nested(event, "shot", "end_location")
                carry_end_location = get_nested(event, "carry", "end_location")

                write_cursor.execute(
                    insert_sql,
                    (
                        event.get("id"),
                        match_id,
                        event.get("index"),
                        event.get("period"),
                        event.get("minute"),
                        event.get("second"),
                        event.get("timestamp"),
                        get_nested(event, "type", "name"),
                        event.get("possession"),
                        get_nested(event, "team", "id"),
                        get_nested(event, "team", "name"),
                        get_nested(event, "player", "id"),
                        get_nested(event, "player", "name"),
                        get_nested(event, "position", "name"),
                        get_location_value(location, 0),
                        get_location_value(location, 1),
                        event.get("duration"),
                        bool(event.get("under_pressure", False)),
                        bool(event.get("counterpress", False)),
                        get_nested(event, "pass", "length"),
                        get_nested(event, "pass", "angle"),
                        get_location_value(pass_end_location, 0),
                        get_location_value(pass_end_location, 1),
                        get_nested(event, "pass", "outcome", "name"),
                        bool(get_nested(event, "pass", "cross", default=False)),
                        bool(get_nested(event, "pass", "switch", default=False)),
                        bool(get_nested(event, "pass", "through_ball", default=False)),
                        bool(get_nested(event, "pass", "shot_assist", default=False)),
                        bool(get_nested(event, "pass", "goal_assist", default=False)),
                        get_nested(event, "shot", "statsbomb_xg"),
                        get_nested(event, "shot", "outcome", "name"),
                        get_location_value(shot_end_location, 0),
                        get_location_value(shot_end_location, 1),
                        get_location_value(carry_end_location, 0),
                        get_location_value(carry_end_location, 1),
                    ),
                )
                rows += 1

        conn.commit()
        logging.info("Staged %s event rows", rows)
        return rows

    except Exception:
        conn.rollback()
        raise
    finally:
        read_cursor.close()
        write_cursor.close()