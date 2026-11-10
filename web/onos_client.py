## equivalent to flows.py of Lecture 3.3

import sys
 
import requests
 
ONOS_HOST = "localhost"
ONOS_PORT = 8181
ONOS_USER = "onos"          #posiblemente cambiar esto
ONOS_PASS = "rocks"         #posiblemente cambiar esto
APP_URL   = f"http://{ONOS_HOST}:{ONOS_PORT}/onos/student-project/hosts" #
 
AUTH    = (ONOS_USER, ONOS_PASS)
TIMEOUT = 5   
 

# Reads the JSON answer and prints result message
def _result(resp) -> tuple[str, str]:
    try:
        data = resp.json()
        return data["result"], data["message"]
    except (ValueError, KeyError):
        return "ONOS_ERROR", f"Unexpected answer from the ONOS controller (HTTP {resp.status_code})"
 



# Authentication && process authentication result (AUTHENTICATED, ALREADY_AUTHENTICATED,
#   HOST_NOT_FOUND, INVALID_MAC, ONOS_ERROR or ONOS_UNREACHABLE)
def authenticate_host(mac: str) -> tuple[str, str]:
    try:
        resp = requests.post(f"{APP_URL}/{mac}", auth=AUTH, timeout=TIMEOUT)    #   POST /onos/student-project/hosts/{mac}
    except requests.RequestException:
        return "ONOS_UNREACHABLE", "Cannot contact the controller"
    return _result(resp)




# Logout && Process logout result (LOGGED_OUT, NOT_AUTHENTICATED,
#   INVALID_MAC, ONOS_ERROR or ONOS_UNREACHABLE)
def logout_host(mac: str) -> tuple[str, str]:
    try:
        resp = requests.delete(f"{APP_URL}/{mac}", auth=AUTH, timeout=TIMEOUT)  #   DELETE /onos/student-project/hosts/{mac}
    except requests.RequestException:
        return "ONOS_UNREACHABLE", "Cannot contact the controller"
    return _result(resp)


 

# MAC array of authenticated hosts 
def get_authenticated_hosts():
    try:
        resp = requests.get(APP_URL, auth=AUTH, timeout=TIMEOUT)    #   GET /onos/student-project/hosts
        host_ids = resp.json()["authenticatedHosts"]      # ["00:00:00:00:00:01/None", ...]
    except (requests.RequestException, ValueError, KeyError):
        return None
    return [host_id.split("/")[0] for host_id in host_ids]  # only the MAC part
 
 
if __name__ == "__main__":
    # Test to be deleted upon creation of the web!!:
    #   python3 onos_client.py list
    #   python3 onos_client.py login  00:00:00:00:00:01
    #   python3 onos_client.py logout 00:00:00:00:00:01
    if len(sys.argv) == 2 and sys.argv[1] == "list":
        print(get_authenticated_hosts())
    elif len(sys.argv) == 3 and sys.argv[1] == "login":
        print(authenticate_host(sys.argv[2]))
    elif len(sys.argv) == 3 and sys.argv[1] == "logout":
        print(logout_host(sys.argv[2]))
    else:
        print("Usage: python3 onos_client.py list | login <mac> | logout <mac>")