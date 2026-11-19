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


#### Addition of users (to be changed in the update of registering users)!!!!
@click.command("add-user")
@click.argument("host")
@click.argument("mac")
@click.option("--password", prompt=True, hide_input=True)
def add_user_command(host, mac, password):
    mac = mac.upper()   # Onos MACs are in uppercase
    db = get_db()
    db.execute(
            "INSERT INTO users (host, mac, password_hash) VALUES (?, ?, ?)",
            (host, mac, generate_password_hash(password)),
        )
    db.commit()
    click.echo(f"User {host} ({mac}) added.")





##### Register with the application
def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    app.cli.add_command(add_user_command)





##### Credential check

DUMMY_HASH = generate_password_hash("dummy-password")
 
#Returns the user (host, mac) if MAC && password are correct, otherwise None
# "None" in all both "unknown host" and "wrong password" cases for preventing user enumeration (OWASP authentication cheat sheet)
def check_credentials(mac, password):
    user = get_db().execute(
        "SELECT host, mac, password_hash FROM users WHERE mac = ?", (mac,)
    ).fetchone()

 
    if user is None:    # unknown host
        check_password_hash(DUMMY_HASH, password)   # OWASP recomendation
        return None
    if not check_password_hash(user["password_hash"], password):    # wrong password
        return None
    return user