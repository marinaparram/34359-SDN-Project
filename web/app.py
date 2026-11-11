import os
 
from flask import Flask, request, render_template
 
import db
import onos_client
 
app = Flask(__name__)
app.config["DATABASE"] = os.path.join(app.root_path, "auth.db")
db.init_app(app)



def show_page(message=None, kind=None, status=200):     # Shows the page form && message of the last action && state table
    authenticated = onos_client.get_authenticated_hosts()   # MACs of the authenticated hosts, or None if ONOS cannot be asked
 
    hosts_State = []
    for user in db.get_hosts():
        if authenticated is None:
            state = "Unknown"
        elif user["mac"] in authenticated:
            state = "Authenticated"
        else:
            state = "Blocked"
        hosts_State.append({"host": user["host"], "mac": user["mac"], "state": state})

    return render_template("index.html", hosts=hosts_State, message=message, kind=kind, onos_ok=authenticated is not None), status



@app.get("/")
def index():
    return show_page()




LOGIN_ANSWERS = {
    "AUTHENTICATED":         ("{host} authenticated: connectivity requested with the other authenticated hosts.", "ok", 200),
    "ALREADY_AUTHENTICATED": ("{host} was already authenticated.", "info", 200),
    "HOST_NOT_FOUND":        ("The controller does not know {host} (maybe run pingall in Mininet).", "error", 502),
    "ONOS_UNREACHABLE":      ("Cannot contact ONOS", "error", 503),
}

@app.post("/login")
def login():
    host = request.form.get("host", "").strip()
    password = request.form.get("password", "")
 
    if not password:
        return show_page("Select a host and type its password.", "error", 400)
 
    user = db.check_credentials(host, password)
    if user is None:
        return show_page("ERROR: invalid credentials.", "error", 401)
 

    result, onos_message = onos_client.authenticate_host(user["mac"])   # Valid credentials -> call the controller with the ID of the host

 
    if result in LOGIN_ANSWERS:     # Show the result
        text, kind, status = LOGIN_ANSWERS[result]
        return show_page(text.format(host=host), kind, status)
    return show_page(f"ONOS error: {onos_message}", "error", 502)   # If it is not our JSON, it is a controller error





LOGOUT_ANSWERS = {
    "LOGGED_OUT":        ("{host} logged out: its connectivity has been withdrawn.", "ok", 200),
    "NOT_AUTHENTICATED": ("{host} was not authenticated.", "info", 200),
    "ONOS_UNREACHABLE":  ("Cannot contact ONOS", "error", 503),
}

@app.post("/logout")
def logout():
    host = request.form.get("host", "").strip()
    password = request.form.get("password", "")
 
    if not password:
        return show_page("Select a host and type its password.", "error", 400)
 
    user = db.check_credentials(host, password)
    if user is None:
        return show_page("ERROR: invalid credentials.", "error", 401)
 

    result, onos_message = onos_client.logout_host(user["mac"])   # Valid credentials -> call the controller with the ID of the host

 
    if result in LOGOUT_ANSWERS:     # Show the result
        text, kind, status = LOGOUT_ANSWERS[result]
        return show_page(text.format(host=host), kind, status)
    return show_page(f"ONOS error: {onos_message}", "error", 502)   # If it is not our JSON, it is a controller error






if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8090, debug=True)