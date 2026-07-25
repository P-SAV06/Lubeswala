#!/usr/bin/env bash
# exit on error
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
# Seed the database dynamically (only if we need it seeded, but running it is safe because the seed script clears old data or we can pass an argument to avoid wiping production data)
python manage.py seed_db
