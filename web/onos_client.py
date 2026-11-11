## equivalent to flows.py of Lecture 3.3
 
import requests
 
ONOS_HOST = "localhost"
ONOS_PORT = 8181
ONOS_USER = "onos"          #posiblemente cambiar esto
ONOS_PASS = "rocks"         #posiblemente cambiar esto
APP_URL   = f"http://{ONOS_HOST}:{ONOS_PORT}/onos/student-project/hosts" #
 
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
 





# Aux:
# Reads the JSON answer and prints result message
def _result(resp) -> tuple[str, str]:
    try:
        data = resp.json()
        return data["result"], data["message"]
    except (ValueError, KeyError):
        return "ONOS_ERROR", f"Unexpected answer from the ONOS controller (HTTP {resp.status_code})"