#!/bin/bash
set -e

DB_NAME="tourism"

sudo -u postgres dropdb --if-exists "$DB_NAME"
sudo -u postgres createdb "$DB_NAME"

sudo -u postgres psql -d "$DB_NAME" -v ON_ERROR_STOP=1 -f create.sql

sudo -u postgres psql -d "$DB_NAME" -v ON_ERROR_STOP=1 -f seed.sql

python3 gen.py

sudo -u postgres psql -d "$DB_NAME" -v ON_ERROR_STOP=1 -f load_data.sql
