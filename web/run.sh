#!/bin/bash
cd "$(dirname "$0")"        # work from the web/ folder

source ../.env
export FLASK_ONOS_USER FLASK_ONOS_PASS   # export the Flask user:pass

flask --app app init-db     # creates the database

python3 app.py  