#!/bin/bash
set -e
sudo -u postgres psql -c "ALTER USER postgres WITH PASSWORD 'postgres';"
sudo -u postgres psql -tc "SELECT 1 FROM pg_database WHERE datname = 'techbazaar_db'" | grep -q 1 || sudo -u postgres psql -c "CREATE DATABASE techbazaar_db OWNER postgres;"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE techbazaar_db TO postgres;"
echo "POSTGRES_SETUP_SUCCESSFUL"
