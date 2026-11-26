#!/bin/bash
cd "$(dirname "$0")"        # work from the web/ folder

source ../.env
export FLASK_ONOS_USER FLASK_ONOS_PASS   # export the Flask user:pass

if [ ! -f auth.db ]; then
    flask --app app init-db
fi    # creates the database

if [ ! -f cert.pem ] || [ ! -f key.pem ]; then
    openssl req -x509 -newkey rsa:2048 -nodes \
        -keyout key.pem -out cert.pem -days 365 \
        -subj "/CN=localhost" \
        -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"
    chmod 600 key.pem
fi


python3 app.py  