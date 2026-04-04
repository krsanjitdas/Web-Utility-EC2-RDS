#!/bin/bash
set -e

echo "Starting MySQL..."
service mysql start

echo "Waiting for MySQL to be ready..."
for i in {1..30}; do
    if mysql -u root -p"$MYSQL_ROOT_PASSWORD" -e "SELECT 1" &>/dev/null; then
        break
    fi
    sleep 1
done

echo "Initializing database..."
python -c "
from app.core.database import DatabaseManager
from app.core.config import Config
db = DatabaseManager.get_instance(Config())
db.init_database()
print('Database initialized successfully')
"

echo "Starting Flask application..."
cd /app
exec python app.py
