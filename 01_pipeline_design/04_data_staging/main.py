import logging

from .db import get_connection
from .load_matches import stage_matches
from .load_events import stage_events


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)


def run():
    conn = get_connection()

    try:
        logging.info("Starting staging transforms")

        match_rows = stage_matches(conn)
        event_rows = stage_events(conn)

        logging.info(
            "Staging complete: matches=%s, events=%s",
            match_rows,
            event_rows,
        )

    finally:
        conn.close()


if __name__ == "__main__":
    run()