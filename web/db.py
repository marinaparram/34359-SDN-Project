import sqlite3
 
import click
from flask import current_app, g

from werkzeug.security import check_password_hash, generate_password_hash



#### demo users (to be deleted)
INITIAL_USERS = [
    ("h1", "00:00:00:00:00:01", "h1pass"),
    ("h2", "00:00:00:00:00:02", "h2pass"),
    ("h3", "00:00:00:00:00:03", "h3pass"),
    ("h4", "00:00:00:00:00:04", "h4pass"),
]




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

    ## demo users addition (to be deleted)
    for host, mac, password in INITIAL_USERS:
        db.execute(
            "INSERT INTO users (host, mac, password_hash) VALUES (?, ?, ?)",
            (host, mac, generate_password_hash(password)),
        )
    db.commit()


@click.command("init-db")
def init_db_command():
    init_db()
    click.echo("Initialized the database.")





##### Register with the application
def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)





##### Queries
 
# Hosts for the drop-down list of the web page && hosts and macs for the status table
def get_hosts():
    return get_db().execute("SELECT host, mac FROM users ORDER BY host").fetchall()




##### Credential check

DUMMY_HASH = generate_password_hash("dummy-password")
 
#Returns the user (host, mac) if host && password are correct, otherwise None
# "None" in all both "unknown host" and "wrong password" cases for preventing user enumeration (OWASP authentication cheat sheet)
def check_credentials(host, password):
    user = get_db().execute(
        "SELECT host, mac, password_hash FROM users WHERE host = ?", (host,)
    ).fetchone()

 
    if user is None:    # unknown host
        check_password_hash(DUMMY_HASH, password)   # OWASP recomendation
        return None
    if not check_password_hash(user["password_hash"], password):    # wrong password
        return None
    return user