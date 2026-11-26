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

First time execution (only): Copy the file content of '_.env.example_' in the file '_.env_', and set your own passwords:

    cp .env.example .env

Every time execution: (start Terminator and split the window into 4 terminals, as usual in prev. lectures)
1. Start ONOS (terminal 1) and wait until it has started:
   
       bazel run onos-local -- clean
3. Replace the ONOS default users (terminal 2) (onos:rocks, karaf:karaf, guest:guest):

       ./setup_onos_users.sh
5. Build and install the ONOS app (terminal 2 or in VSC/Intellij terminal window):
   
       /student-project$ mvn clean package -DskipTests
       /student-project$ source ../.env && export ONOS_WEB_PASS=$ONOS_ADMIN_PASS
       /student-project$ onos-app localhost reinstall target/student-project-1.0-SNAPSHOT.oar
7. Start the topology (terminal 2), e.g.:
   
       sudo python3 mininet_topo.py
9. Deactivate and activate ONOS apps (terminal 3):
    
       onos-app localhost deactivate org.onosproject.fwd
       onos-app localhost activate org.student.project
11. Start the web app (terminal 4):
    
       _./web/run.sh_
13. Open _http://localhost:8090_
