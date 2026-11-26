## equivalent to flows.py of Lecture 3.3
 
import requests
import ipaddress
import os
 
ONOS_HOST = "localhost"
ONOS_PORT = 8181
ONOS_USER = os.environ.get("FLASK_ONOS_USER")   # "onos"        Credentials not written on the code, they come from environment variables (.env)
ONOS_PASS = os.environ.get("FLASK_ONOS_PASS")   # "rocks"        
APP_URL   = f"http://{ONOS_HOST}:{ONOS_PORT}/onos/student-project/hosts" #  Student Proyect app 
ONOS_URL = f"http://{ONOS_HOST}:{ONOS_PORT}/onos/v1/hosts"    # ONOS rest api


if not ONOS_USER or not ONOS_PASS:
    raise SystemExit("ERROR: Set FLASK_ONOS_USER and FLASK_ONOS_PASS in .env (read README.MD) ")
AUTH    = (ONOS_USER, ONOS_PASS)
TIMEOUT = 5   
 

 



# POST call:     Authentication && process authentication result (AUTHENTICATED, ALREADY_AUTHENTICATED,
#   HOST_NOT_FOUND, INVALID_MAC, ONOS_ERROR or ONOS_UNREACHABLE)
def authenticate_host(mac: str) -> tuple[str, str]:
    try:
        resp = requests.post(f"{APP_URL}/{mac}", auth=AUTH, timeout=TIMEOUT)    #   POST /onos/student-project/hosts/{mac}
    except requests.RequestException:
        return "ONOS_UNREACHABLE", "Cannot contact the controller"
    return _result(resp)




# DELETE call:    Logout && Process logout result (LOGGED_OUT, NOT_AUTHENTICATED,
#   INVALID_MAC, ONOS_ERROR or ONOS_UNREACHABLE)
def logout_host(mac: str) -> tuple[str, str]:
    try:
        resp = requests.delete(f"{APP_URL}/{mac}", auth=AUTH, timeout=TIMEOUT)  #   DELETE /onos/student-project/hosts/{mac}
    except requests.RequestException:
        return "ONOS_UNREACHABLE", "Cannot contact the controller"
    return _result(resp)


 

# GET call:     MAC array of authenticated hosts 
def get_authenticated_hosts():
    try:
        resp = requests.get(APP_URL, auth=AUTH, timeout=TIMEOUT)    #   GET /onos/student-project/hosts
        host_ids = resp.json()["authenticatedHosts"]      # ["00:00:00:00:00:01/None", ...]
    except (requests.RequestException, ValueError, KeyError):
        return None
    return [host_id.split("/")[0] for host_id in host_ids]  # only the MAC part
 


# GET call (ONOS API):      host discovered in the network
def get_network_hosts():
    try:
        resp = requests.get(ONOS_URL, auth=AUTH, timeout=TIMEOUT)    #   GET /onos/v1/hosts
        onos_hosts = resp.json()["hosts"]
    except (requests.RequestException, ValueError, KeyError):
        return None     #   If onos is not working

    hosts = []
    for host in onos_hosts:
        for ip in host["ipAddresses"]:
            if ipaddress.ip_address(ip).version == 4:       # only host with IPv4 are added
                hosts.append({"ip": ip, "mac": host["mac"]})

    hosts.sort(key=lambda h: ipaddress.ip_address(h["ip"]))
    return hosts






# Aux:
# Reads the JSON answer and prints result message
def _result(resp) -> tuple[str, str]:
    try:
        data = resp.json()
        return data["result"], data["message"]
    except (ValueError, KeyError):
        return "ONOS_ERROR", f"Unexpected answer from the ONOS controller (HTTP {resp.status_code})"