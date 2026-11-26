import os
 
from flask import Flask, request, render_template
 
import db
import onos_client
 
app = Flask(__name__)
app.config["DATABASE"] = os.path.join(app.root_path, "auth.db")
db.init_app(app)



def show_page(message=None, kind=None, status=200):     # Shows the page form && message of the last action && state table
    network_hosts = onos_client.get_network_hosts()         # hosts discovered by onos, None if ONOS cannot be asked
    authenticated = onos_client.get_authenticated_hosts()   # MACs of the authenticated hosts, or None if ONOS cannot be asked
    registered    = db.get_registered_macs()                # MACs of the hosts that have a password
 
    hosts = []
    for host in network_hosts or []:
        if authenticated is None:
            state = "Unknown"
        elif host["mac"] in authenticated:
            state = "Authenticated"
        else:
            state = "Blocked"
        hosts.append({"ip": host["ip"], "mac": host["mac"], "state": state, "registered": host["mac"] in registered})

    return render_template("index.html", hosts=hosts, message=message, kind=kind, onos_ok=network_hosts is not None, app_ok=authenticated is not None), status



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
    ip = request.form.get("ip", "").strip()
    password = request.form.get("password", "")
 
    if not password:
        return show_page("Select a host and type its password.", "error", 400)


    network_hosts = onos_client.get_network_hosts()
    if network_hosts is None:
        return show_page("Cannot contact ONOS", "error", 503)
    mac = ""
    for host in network_hosts:
        if host["ip"] == ip:
            mac = host["mac"]
    
    user = db.check_credentials(mac, password)
    if user is None:
        return show_page("ERROR: invalid credentials.", "error", 401)
 

    result, onos_message = onos_client.authenticate_host(user["mac"])   # Valid credentials -> call the controller with the ID of the host

 
    if result in LOGIN_ANSWERS:     # Show the result
        text, kind, status = LOGIN_ANSWERS[result]
        return show_page(text.format(host=ip), kind, status)
    return show_page(f"ONOS error: {onos_message}", "error", 502)   # If it is not our JSON, it is a controller error





LOGOUT_ANSWERS = {
    "LOGGED_OUT":        ("{host} logged out: its connectivity has been withdrawn.", "ok", 200),
    "NOT_AUTHENTICATED": ("{host} was not authenticated.", "info", 200),
    "ONOS_UNREACHABLE":  ("Cannot contact ONOS", "error", 503),
}

@app.post("/logout")
def logout():
    ip = request.form.get("ip", "").strip()
    password = request.form.get("password", "")
 
    if not password:
        return show_page("Select a host and type its password.", "error", 400)

    network_hosts = onos_client.get_network_hosts()
    if network_hosts is None:
        return show_page("Cannot contact ONOS", "error", 503)
    mac = ""
    for host in network_hosts:
        if host["ip"] == ip:
            mac = host["mac"]
 
    user = db.check_credentials(mac, password)
    if user is None:
        return show_page("ERROR: invalid credentials.", "error", 401)
 

    result, onos_message = onos_client.logout_host(user["mac"])   # Valid credentials -> call the controller with the ID of the host

 
    if result in LOGOUT_ANSWERS:     # Show the result
        text, kind, status = LOGOUT_ANSWERS[result]
        return show_page(text.format(host=ip), kind, status)
    return show_page(f"ONOS error: {onos_message}", "error", 502)   # If it is not our JSON, it is a controller error




@app.post("/register")
def register():
    ip = request.form.get("ip", "").strip()
    password = request.form.get("password", "")

    if not password:
        return show_page("Select a host and type a password.", "error", 400)

    network_hosts = onos_client.get_network_hosts()
    if network_hosts is None:
        return show_page("Cannot contact ONOS", "error", 503)
    mac = ""
    for host in network_hosts:
        if host["ip"] == ip:
            mac = host["mac"]

    if not db.add_user(mac, password):# False: the MAC already has a password
        return show_page(f"{ip} is already registered.", "info", 409)

    return show_page(f"{ip} registered: you can now log in.", "ok", 201)




if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8090, debug=True, ssl_context=("cert.pem", "key.pem"))