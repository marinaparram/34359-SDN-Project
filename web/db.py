import sqlite3
 
import click
from flask import current_app, g

from werkzeug.security import check_password_hash, generate_password_hash







##### Connect to the database
# Any queries and operations are performed using the connection (tied to the request), 
# which is closed after the response is sent
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(
            current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row

    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:

        db.close()





##### Create the tables
def init_db():
    db = get_db()

    with current_app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf8"))

    db.commit()





@click.command("init-db")
def init_db_command():
    init_db()
    click.echo("Initialized the database.")


##### Register with the application
def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)



##### Web registration
# Addition of a host (user) with a password. Returns False if the MAC is already registered.
# Used by the web registration (Sign up) and by the add-user command.
def add_user(mac, password):
    mac = mac.upper()   # Onos MACs are in uppercase
    db = get_db()
    try:
        db.execute(
                "INSERT INTO users (mac, password_hash) VALUES (?, ?)",
                (mac, generate_password_hash(password)),    # ONOS MACs are in upper case
            )
        db.commit()
    except sqlite3.IntegrityError:      # if MAC already registred in the database
        return False
    return True

# Dropdown of registred host (MACs of the hosts that have a password)
def get_registered_macs():
    rows = get_db().execute("SELECT mac FROM users").fetchall()
    return [row["mac"] for row in rows]






##### Credential check

#Returns the user (host, mac) if MAC && password are correct, otherwise None
# "None" in all both "unknown host" and "wrong password" cases for preventing user enumeration (OWASP authentication cheat sheet)
def check_credentials(mac, password):
    user = get_db().execute(
        "SELECT mac, password_hash FROM users WHERE mac = ?", (mac,)
    ).fetchone()

    if user is None:    # unknown host
        check_password_hash("passOfNonexistentUser", password)
        return None
    if not check_password_hash(user["password_hash"], password):    # wrong password
        return None
    return user