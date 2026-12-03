# 34359-SDN-Project
Project 10: Authentication Service
Before any host can send (or receive) network traffic, each host must first authenticate with an authentication service, via a web interface. The web interface is associated to a web application managing the authentication operation, as well as communicating to ONOS via its REST API. Your project should follow the following workflow:
  1. Initially all hosts are disabled to transmit / receive, by the network.
  2. In order to be authenticated, a host user should visit a web interface and enter his credentials. The web interface should submit the info to a web server running a web application, to verify the credentials:
    a. If the credentials are invalid the web server should return an ERROR message.
    b. If the credentials are valid the web server should issue a REST call to the SDN Controller containing the ID of the host.
  3. Upon reception of a REST call from the web application, the SDN controller should then enable connectivity in the network for the corresponding host.
  4. The web application should reply to the user, via its web interface of the result of the operation.



## How to run

First time only:

    cp .env.example .env                       # then set your own passwords
    chmod +x setup_onos_users.sh web/run.sh

Every time (Terminator with 4 terminals; run the commands from the project folder):

1. **Terminal 1** – start ONOS and wait until it has started:

       cd ~/onos && bazel run onos-local -- clean

2. **Terminal 2** – replace the ONOS default users with the users you have created in ".env":

       ./setup_onos_users.sh

3. **Terminal 2** – build and install the ONOS app, and deactivate reactive forwarding:

       cd student-project
       mvn clean package -DskipTests
       source ../.env && export ONOS_WEB_PASS=$ONOS_ADMIN_PASS
       onos-app localhost reinstall target/student-project-1.0-SNAPSHOT.oar
       onos-app localhost activate org.student.project
       onos-app localhost deactivate org.onosproject.fwd

4. **Terminal 3** – start a topology (`mininet_topo.py`, `mininet_ring.py` or `mininet_tree.py`) and let ONOS discover the hosts:

       sudo python3 topologies/mininet_topo.py
       mininet> pingall          # fails (hosts are blocked), but ONOS learns the hosts

5. **Terminal 4** – start the web app:

       ./web/run.sh

6. Open **https://localhost:8090** in a browser and accept the self-signed certificate warning.
