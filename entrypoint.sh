#!/bin/sh

set -e   # Stop immediately if any command fails

echo "Waiting for PostgreSQL to be ready..."

# This loop tries to connect to port 5432 on the "db" host every second until it succeeds.
python -c "
import socket, time, sys
while True:
    try:
        s = socket.create_connection(('db', 5432), timeout=2)
        s.close()
        break
    except (socket.error, ConnectionRefusedError):
        print('  PostgreSQL not ready yet, retrying...')
        time.sleep(1)
"

echo "PostgreSQL is up!"
echo ""

# Only the api service sets RUN_MIGRATIONS=true.
# The worker skips this to avoid a race condition where both try to create
# the alembic_version table at the same time and one crashes.
if [ "$RUN_MIGRATIONS" = "true" ]; then
    echo "Running Alembic migrations..."
    alembic upgrade head
    echo "Migrations done!"
    echo ""
fi

echo "Starting application..."
exec "$@"
