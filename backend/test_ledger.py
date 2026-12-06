
from app.database.ledger import (
    initialize_database,
    record_event,
    get_connection
)


def main():

    # Create database and table
    initialize_database()

    # Insert a test event
    record_event(
        run_id="test_run_001",
        agent_name="Lead Agent",
        event_type="PLAN_CREATED",
        content="Lead Agent successfully created a specialist team."
    )

    # Read the saved event
    connection = get_connection()

    try:
        events = connection.execute(
            "SELECT * FROM agent_events"
        ).fetchall()

        for event in events:
            print(dict(event))

    finally:
        connection.close()


if __name__ == "__main__":
    main()
