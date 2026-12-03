#!/bin/bash

# Replaces the ONOS default users (onos:rocks, karaf:karaf, guest:guest) with a new admin password and a user for the Flask web app

# To be run after every "bazel run onos-local -- clean", because "clean" regenerates users.properties with the default users.
 
USERS_FILE=/tmp/onos-2.7.0/apache-karaf-4.2.9/etc/users.properties
 
# Load the passwords from .env
source .env
 
if [ -z "$ONOS_ADMIN_PASS" ] || [ -z "$FLASK_ONOS_PASS" ] || [ -z "$FLASK_ONOS_USER" ]; then
    echo "ERROR: set ONOS_ADMIN_PASS FLASK_ONOS_USER and FLASK_ONOS_PASS in .env (read README.MD)"
    exit 1
fi
 
if [ ! -f "$USERS_FILE" ]; then
    echo "ERROR: $USERS_FILE not found (check if ONOS is running)"
    exit 1
fi
 
# Overwrite the file
cat > "$USERS_FILE" << EOF
onos = $ONOS_ADMIN_PASS,_g_:admingroup
$FLASK_ONOS_USER = $FLASK_ONOS_PASS,_g_:flaskgroup
 
_g_\:admingroup = group,admin,manager,viewer,systembundles,ssh,webconsole
_g_\:flaskgroup = group,admin,viewer
EOF
 
echo "ONOS users updated: onos (full admin), $FLASK_ONOS_USER (REST API only)"